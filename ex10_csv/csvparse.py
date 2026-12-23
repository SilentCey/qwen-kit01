"""ex10 — voir SPEC.md. Interdit : le module csv."""


class CSVError(ValueError):
    def __init__(self, line, message="erreur CSV"):
        self.line = line
        super().__init__(f"{message} (ligne {line})")


def _check_delimiter(delimiter):
    if not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter in ('"', "\r", "\n"):
        raise ValueError(f"délimiteur invalide : {delimiter!r}")


def parse_csv(text, delimiter=","):
    _check_delimiter(delimiter)
    if not isinstance(text, str):
        raise ValueError(f"attendu str, reçu {text!r}")
    rows = []
    n = len(text)
    i = 0
    line = 1

    def skip_newline():
        nonlocal i, line
        if text[i] == "\r" and i + 1 < n and text[i + 1] == "\n":
            i += 2
        else:
            i += 1
        line += 1

    while i < n:
        row = []
        while True:
            if i < n and text[i] == '"':
                # champ entre guillemets
                field_start_line = line
                i += 1
                buf = []
                while True:
                    if i >= n:
                        raise CSVError(field_start_line, "guillemet jamais fermé")
                    ch = text[i]
                    if ch == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            i += 1
                            break
                    elif ch == "\r":
                        if i + 1 < n and text[i + 1] == "\n":
                            buf.append("\r\n")
                            line += 1
                            i += 2
                        else:
                            buf.append("\r")
                            i += 1
                    elif ch == "\n":
                        buf.append("\n")
                        line += 1
                        i += 1
                    else:
                        buf.append(ch)
                        i += 1
                row.append("".join(buf))
                if i >= n:
                    break
                ch = text[i]
                if ch == delimiter:
                    i += 1
                    continue
                if ch == "\n":
                    skip_newline()
                    break
                if ch == "\r" and i + 1 < n and text[i + 1] == "\n":
                    skip_newline()
                    break
                raise CSVError(line, "caractère inattendu après le guillemet fermant")
            else:
                # champ simple, ou champ vide
                if i >= n:
                    row.append("")
                    break
                j = i
                while j < n:
                    ch = text[j]
                    if ch == delimiter or ch == "\n":
                        break
                    if ch == "\r" and j + 1 < n and text[j + 1] == "\n":
                        break
                    if ch == '"':
                        raise CSVError(line, 'guillemet dans un champ non entre guillemets')
                    j += 1
                row.append(text[i:j])
                if j >= n:
                    i = j
                    break
                if text[j] == delimiter:
                    i = j + 1
                    continue
                i = j
                skip_newline()
                break
        rows.append(row)
    return rows


def write_csv(rows, delimiter=","):
    _check_delimiter(delimiter)
    if not isinstance(rows, list):
        raise ValueError(f"attendu une liste de lignes, reçu {rows!r}")
    out = []
    for row in rows:
        if not row:
            raise ValueError("ligne sans aucun champ")
        fields = []
        for field in row:
            if not isinstance(field, str):
                raise ValueError(f"champ non str : {field!r}")
            if (delimiter in field or '"' in field
                    or "\n" in field or "\r" in field):
                fields.append('"' + field.replace('"', '""') + '"')
            else:
                fields.append(field)
        out.append(delimiter.join(fields))
    if not out:
        return ""
    return "\n".join(out) + "\n"
