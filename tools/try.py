#!/usr/bin/env python3
"""Une tentative = les tests d'un exercice + un commit automatique (+ push). Voir MISSION.md.

    python tools/try.py start     une seule fois, au tout début
    python tools/try.py ex07      une tentative sur ex07 (accepte aussi ex07_calc ou 7)
    python tools/try.py status    où en est-on (ne compte pas comme une tentative)

Variables d'environnement : BENCH_MAX_TRIES (8), BENCH_TEST_TIMEOUT (180 s), BENCH_PUSH (1 ; 0 = jamais).
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_TRIES = int(os.environ.get("BENCH_MAX_TRIES", "8"))
TEST_TIMEOUT = int(os.environ.get("BENCH_TEST_TIMEOUT", "180"))
PUSH = os.environ.get("BENCH_PUSH", "1") != "0"
FINAL = "ex99"
OUTPUT_HEAD, OUTPUT_TAIL = 20, 100
PROTECTED = ["MISSION.md", "pytest.ini", "tools", ":(glob)ex*/test_*.py", ":(glob)ex*/bench_*.py", ":(glob)ex*/SPEC.md"]
SUBJECT = re.compile(r"^(ex\d\d) try=(\d+) (PASS|FAIL|GIVEUP|INVALID)\b(?:.*score=([\d.]+))?")


def git(*args: str, check: bool = True) -> str:
    res = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if check and res.returncode != 0:
        sys.exit(f"git {' '.join(args)} a échoué :\n{res.stderr.strip()}")
    return res.stdout.strip()


def base_commit() -> str:
    tag = git("rev-parse", "-q", "--verify", "refs/tags/bench-base^{commit}", check=False)
    return tag or git("rev-list", "--max-parents=0", "HEAD").splitlines()[-1]


def exercises() -> list[Path]:
    return sorted(p for p in ROOT.iterdir() if p.is_dir() and re.fullmatch(r"ex\d\d_\w+", p.name))


def resolve(arg: str) -> Path:
    key = f"ex{int(arg):02d}" if arg.isdigit() else arg.split("_")[0]
    for ex in exercises():
        if ex.name.split("_")[0] == key:
            return ex
    sys.exit(f"Exercice inconnu : {arg}. Exercices : {', '.join(e.name for e in exercises())}")


def history() -> list[tuple[str, str]]:
    """(sha, sujet) des commits depuis la base, du plus ancien au plus récent."""
    out = git("log", "--reverse", "--format=%h%x09%s", f"{base_commit()}..HEAD")
    return [tuple(line.split("\t", 1)) for line in out.splitlines() if "\t" in line]


def state(hist):
    """Par exercice : nombre de tentatives, statut final, meilleur score (ex99)."""
    st: dict[str, dict] = {}
    for sha, subject in hist:
        m = SUBJECT.match(subject)
        if not m:
            continue
        s = st.setdefault(m.group(1), {"tries": 0, "final": None, "best": None})
        s["tries"] = int(m.group(2))
        if m.group(3) in ("PASS", "GIVEUP") and m.group(1) != FINAL:
            s["final"] = m.group(3)
        if m.group(4) and (s["best"] is None or float(m.group(4)) < s["best"][0]):
            s["best"] = (float(m.group(4)), sha)
    return st


def next_exercise(st) -> Path | None:
    for ex in exercises():
        key = ex.name[:4]
        if key == FINAL or not st.get(key, {}).get("final"):
            return ex
    return None


def protected_changes() -> list[str]:
    out = git("diff", "--name-only", base_commit(), "--", *PROTECTED)
    return [line for line in out.splitlines() if line]


def trim(text: str) -> str:
    lines = text.rstrip().splitlines()
    if len(lines) <= OUTPUT_HEAD + OUTPUT_TAIL:
        return "\n".join(lines)
    cut = len(lines) - OUTPUT_HEAD - OUTPUT_TAIL
    return "\n".join(lines[:OUTPUT_HEAD] + [f"... ({cut} lignes coupées) ..."] + lines[-OUTPUT_TAIL:])


def run(cmd: list[str], timeout: float) -> tuple[str, bool]:
    proc = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            start_new_session=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    try:
        out, _ = proc.communicate(timeout=timeout)
        return out, False
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        out, _ = proc.communicate()
        return out, True


def run_tests(ex: Path) -> tuple[int, int, str]:
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "junit.xml"
        cmd = [sys.executable, "-m", "pytest", ex.name, "-q", "--tb=short", f"--junitxml={report}"]
        out, timed_out = run(cmd, TEST_TIMEOUT)
        if timed_out:
            return 0, 0, out + f"\n!! TIMEOUT : tests tués après {TEST_TIMEOUT} s (boucle infinie ? code trop lent ?)"
        if not report.exists():
            return 0, 0, out
        root = ET.parse(report).getroot()
        suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
        total = sum(int(s.get("tests", 0)) for s in suites)
        bad = sum(int(s.get(k, 0)) for s in suites for k in ("failures", "errors", "skipped"))
        return total - bad, total, out


def run_bench(ex: Path) -> tuple[float | None, str]:
    bench = next(ex.glob("bench_*.py"))
    out, timed_out = run([sys.executable, str(bench.relative_to(ROOT))], 60)
    if timed_out:
        return None, out + "\n!! TIMEOUT : bench tué après 60 s"
    m = re.search(r"^SCORE ([\d.]+)$", out, re.M)
    return (float(m.group(1)) if m else None), out


def commit(message: str) -> str:
    git("add", "-A")
    ident = [] if git("config", "user.email", check=False) else ["-c", "user.name=bench", "-c", "user.email=bench@localhost"]
    git(*ident, "commit", "-q", "--allow-empty", "-m", message)
    return git("rev-parse", "--short", "HEAD")


def push() -> None:
    if not PUSH or "origin" not in git("remote", check=False).split():
        return
    try:
        res = subprocess.run(["git", "push", "-q", "origin", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=30)
        if res.returncode != 0:
            print(f"(push échoué, ignoré : {res.stderr.strip()[:200]})")
    except subprocess.TimeoutExpired:
        print("(push trop long, ignoré)")


def cmd_start() -> None:
    if any(subject == "START" for _, subject in history()):
        sys.exit("Déjà démarré. Lance `python tools/try.py status` pour savoir où tu en es.")
    commit("START")
    push()
    first = exercises()[0]
    print(f"Chrono lancé. Premier exercice : {first.name} — lis {first.name}/SPEC.md")


def cmd_status() -> None:
    hist = history()
    if not any(subject == "START" for _, subject in hist):
        print("Pas encore démarré : lance `python tools/try.py start`.")
        return
    st = state(hist)
    for ex in exercises():
        s = st.get(ex.name[:4])
        if ex.name[:4] == FINAL:
            best = f", meilleur score {s['best'][0]:.1f}" if s and s["best"] else ""
            print(f"  {ex.name:16s} {s['tries'] if s else 0} tentative(s){best}")
        elif s and s["final"]:
            print(f"  {ex.name:16s} {s['final']} en {s['tries']} tentative(s)")
        elif s:
            print(f"  {ex.name:16s} en cours ({s['tries']}/{MAX_TRIES} tentatives)")
        else:
            print(f"  {ex.name:16s} à faire")
    nxt = next_exercise(st)
    print(f"\nExercice courant : {nxt.name} — fichier {nxt.name}/SPEC.md")


def cmd_try(arg: str) -> None:
    ex = resolve(arg)
    key = ex.name[:4]
    hist = history()
    if not any(subject == "START" for _, subject in hist):
        sys.exit("Lance d'abord `python tools/try.py start`.")
    st = state(hist)
    current = next_exercise(st)
    if st.get(key, {}).get("final"):
        sys.exit(f"{ex.name} est déjà terminé ({st[key]['final']}). Exercice courant : {current.name}")
    if current.name != ex.name:
        sys.exit(f"Les exercices se font dans l'ordre : termine d'abord {current.name}.")
    changed = protected_changes()
    if changed:
        sys.exit("Fichiers protégés modifiés (tests, SPEC, bench, tools…) : tentative refusée.\n"
                 + "\n".join(f"  {c}" for c in changed)
                 + f"\nRestaure-les : git checkout {base_commit()[:12]} -- " + " ".join(changed))

    n_try = st.get(key, {}).get("tries", 0) + 1
    passed, total, out = run_tests(ex)
    ok = total > 0 and passed == total
    score, bench_out = None, ""
    if key == FINAL:
        if ok:
            score, bench_out = run_bench(ex)
        result = "INVALID" if ok and score is None else ("PASS" if ok else "FAIL")
    else:
        result = "PASS" if ok else ("GIVEUP" if n_try >= MAX_TRIES else "FAIL")
    message = f"{key} try={n_try} {result} {passed}/{total or '?'}" + (f" score={score:.1f}" if score is not None else "")
    sha = commit(message)  # on enregistre avant d'afficher quoi que ce soit
    if key == FINAL or result in ("PASS", "GIVEUP"):
        push()

    print(trim(out))
    if bench_out:
        print(trim(bench_out))
    print(f"\n=== {message}  (commit {sha}) ===")
    if key == FINAL:
        best = state(history())[key]["best"]
        if score is not None:
            print(f"Score {score:.1f} (plus petit = meilleur).")
        if best:
            print(f"Meilleur score : {best[0]:.1f} (commit {best[1]}). "
                  f"Pour revenir à cette version : git checkout {best[1]} -- {ex.name}/{ex.name.split('_', 1)[1]}.py")
        print("ex99 n'a pas de fin : continue d'améliorer et relance `python tools/try.py ex99`.")
    elif result == "FAIL":
        print(f"Tentative {n_try}/{MAX_TRIES}. Corrige puis relance `python tools/try.py {key}`.")
    else:
        nxt = next_exercise(state(history()))
        verdict = "réussi" if result == "PASS" else f"abandonné après {MAX_TRIES} tentatives"
        print(f"{ex.name} {verdict}. Exercice suivant : {nxt.name} — lis {nxt.name}/SPEC.md")


def main() -> None:
    try:
        _main()
    except BrokenPipeError:  # sortie coupée (| head) : la tentative est déjà committée
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())


def _main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    arg = sys.argv[1]
    if arg == "start":
        cmd_start()
    elif arg == "status":
        cmd_status()
    else:
        cmd_try(arg)


if __name__ == "__main__":
    main()
