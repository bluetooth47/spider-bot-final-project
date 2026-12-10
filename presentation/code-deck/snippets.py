"""Cut the code snippets for the code deck straight out of the source files and colour them.

Writes snippets.json: for each snippet, its file, and for each line the source line number
and a list of [text, colour-role] runs. Run with a Python that has pygments:
    python snippets.py
"""
import json
import os
import sys

from pygments import lex
from pygments.lexers import PythonLexer, JavascriptLexer
from pygments.token import Token

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GAP = "gap"

# id: (file, language, [ (first, last) line ranges or GAP ])
SNIPPETS = {
    "boot":      ("main.py", "py", [(1586, 1593), GAP, (1596, 1607)]),
    "main":      ("main.py", "py", [(1571, 1583)]),
    "routes":    ("main.py", "py", [(1517, 1520), GAP, (1543, 1544), GAP, (1559, 1569)]),
    "browser":   ("main.py", "js", [(492, 503)]),
    "drive":     ("walk.py", "py", [(34, 44), GAP, (51, 58)]),
    "run":       ("walk.py", "py", [(63, 85)]),
    "tick":      ("servos.py", "py", [(154, 165), GAP, (178, 182)]),
    "pca":       ("servos.py", "py", [(33, 53)]),
    "camera":    ("main.py", "py", [(1165, 1187)]),
    "offer":     ("main.py", "py", [(1120, 1142)]),
    "log":       ("eventlog.py", "py", [(24, 42)]),
    "config":    ("servos.py", "py", [(97, 103), GAP, (110, 115), GAP, (124, 128)]),
}


def role(tt):
    if tt in Token.Comment or tt in Token.Literal.String.Doc:
        return "comment"
    if tt in Token.Keyword:
        return "keyword"
    if tt in Token.Literal.String:
        return "string"
    if tt in Token.Literal.Number:
        return "number"
    if tt in Token.Name.Function or tt in Token.Name.Builtin:
        return "func"
    if tt in Token.Name.Class or tt in Token.Name.Decorator:
        return "cls"
    if tt in Token.Operator or tt in Token.Punctuation:
        return "punct"
    return "text"


def colour_lines(code, lang):
    lexer = PythonLexer() if lang == "py" else JavascriptLexer()
    lines, cur = [], []
    for tt, val in lex(code, lexer):
        parts = val.split("\n")
        for i, part in enumerate(parts):
            if i:
                lines.append(cur)
                cur = []
            if part:
                r = role(tt)
                if cur and cur[-1][1] == r:
                    cur[-1][0] += part
                else:
                    cur.append([part, r])
    if cur:
        lines.append(cur)
    return lines


def main():
    out = {}
    for sid, (fname, lang, ranges) in SNIPPETS.items():
        src = open(os.path.join(ROOT, fname)).read().split("\n")
        rows = []
        allb = [l for r in ranges if r != GAP for l in src[r[0] - 1:r[1]]]
        ind = min((len(l) - len(l.lstrip()) for l in allb if l.strip()), default=0)
        for r in ranges:
            if r == GAP:
                rows.append({"n": None, "runs": [["    ...", "comment"]]})
                continue
            a, b = r
            block = src[a - 1:b]
            text = "\n".join(l[ind:] for l in block)
            for i, runs in enumerate(colour_lines(text + "\n", lang)[:len(block)]):
                rows.append({"n": a + i, "runs": runs})
        # one shared dedent across blocks keeps relative indents right
        out[sid] = {"file": fname, "lang": lang, "rows": rows,
                    "maxlen": max(sum(len(t) for t, _ in r["runs"]) for r in rows)}
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "snippets.json"), "w"), indent=1)
    for sid, s in out.items():
        print("%-8s %-12s %2d lines, widest %d" % (sid, s["file"], len(s["rows"]), s["maxlen"]))


main()
