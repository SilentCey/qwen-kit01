"""ex11 — voir SPEC.md."""


def _check_width(width):
    if not isinstance(width, int) or isinstance(width, bool) or width < 1:
        raise ValueError(f"largeur invalide : {width!r}")


def _split_words(paragraph_lines):
    words = []
    for line in paragraph_lines:
        words.extend(line.split())
    return words


def justify(text, width):
    _check_width(width)
    if not isinstance(text, str):
        raise ValueError(f"attendu str, reçu {text!r}")

    # paragraphes : blocs de lignes non vides
    paragraphs = []
    current = []
    for line in text.split("\n"):
        if line.strip() == "":
            if current:
                paragraphs.append(current)
            current = []
        else:
            current.append(line)
    if current:
        paragraphs.append(current)

    out_lines = []
    for paragraph in paragraphs:
        words = _split_words(paragraph)
        # coupure des mots trop longs
        cut = []
        for word in words:
            if len(word) > width:
                for k in range(0, len(word), width):
                    cut.append(word[k:k + width])
            else:
                cut.append(word)
        words = cut
        if not words:
            continue

        par_lines = []
        i = 0
        total = len(words)
        while i < total:
            # remplir la ligne par gloutonnement
            count = 1
            used = len(words[i])
            j = i + 1
            while j < total and used + 1 + len(words[j]) <= width:
                used += 1 + len(words[j])
                count += 1
                j += 1
            chunk = words[i:j]
            if j == total:
                # dernière ligne : espaces simples, sans espace final
                par_lines.append(" ".join(chunk))
            elif count == 1:
                # mot seul : aligné à gauche, complété à droite
                par_lines.append(chunk[0] + " " * (width - len(chunk[0])))
            else:
                gaps = count - 1
                word_total = sum(len(w) for w in chunk)
                extra = width - word_total - gaps
                base = extra // gaps
                left = extra % gaps
                parts = []
                for gi in range(gaps):
                    pad = base + (1 if gi < left else 0)
                    parts.append(chunk[gi] + " " * (1 + pad))
                parts.append(chunk[-1])
                par_lines.append("".join(parts))
            i = j
        if out_lines:
            out_lines.append("")
        out_lines.extend(par_lines)
    return out_lines
