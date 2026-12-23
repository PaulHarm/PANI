"""Freigabeprüfung: stoppt eine Veröffentlichung mit unfertigen Angaben.

python _tools/freigabe.py                 prüft den Ordner
python _tools/freigabe.py --commit <sha>  prüft einen Commit (so ruft es der Push-Schutz auf)
python _tools/freigabe.py --einrichten    legt den Push-Schutz für main in diesem Repository an

Fehlercode 1 bei Befunden. Geprüft wird nur, was GitHub Pages veröffentlicht.
"""
import html, re, subprocess, sys
from pathlib import Path

INTERN = re.compile(r"^(?:[_.]|tests/)|/[_.]|\.md$")
FILMNUMMER = re.compile(r"30[\s/\-()]*23125")          # 030 23125 000 bis 999: für Film und Fernsehen reserviert
KLAMMER = re.compile(r"\[[^\[\]]{2,}\]")
UNFERTIG = re.compile(r"platzhalter|placeholder|musternummer|sample number|lorem ipsum", re.I)
HOOK = """#!/bin/sh
# PANI: Push nach main nur mit bestandener Freigabeprüfung (_tools/freigabe.py)
while read lokal sha ziel alt; do
  [ "$ziel" = "refs/heads/main" ] || continue
  case "$sha" in *[!0]*) ;; *) continue ;; esac
  if ! git cat-file -e "$sha:_tools/freigabe.py" 2>/dev/null; then
    echo "Gestoppt: Dieser Stand enthält keine Freigabeprüfung (_tools/freigabe.py)." >&2; exit 1
  fi
  git show "$sha:_tools/freigabe.py" | python -X utf8 - --commit "$sha" >&2 || exit 1
done
exit 0
"""


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, check=True).stdout


def dateien(commit):
    if commit:
        for n in git("ls-tree", "-r", "-z", "--name-only", commit).decode("utf-8").split("\0"):
            if n and not INTERN.search(n) and n.endswith((".html", ".js", ".webmanifest")):
                yield n, git("show", f"{commit}:{n}").decode("utf-8")
    else:
        wurzel = Path(__file__).resolve().parents[1]
        for p in sorted(wurzel.rglob("*")):
            n = p.relative_to(wurzel).as_posix()
            if p.is_file() and not INTERN.search(n) and p.suffix in (".html", ".js", ".webmanifest"):
                yield n, p.read_text(encoding="utf-8")


def pruefe(name, s):
    zeile = lambda i: s.count("\n", 0, i) + 1
    for m in FILMNUMMER.finditer(s):
        yield zeile(m.start()), "Filmnummer", s[m.start():m.end() + 4]
    if not name.endswith(".html"):
        return
    leer = lambda m: re.sub(r"[^\n]", " ", m[0])       # Zeilen und Positionen bleiben erhalten
    for m in re.finditer(r"<!--.*?-->", s, re.S):
        if UNFERTIG.search(m[0]):
            yield zeile(m.start()), "Unfertig (Kommentar)", m[0]
    sicht = re.sub(r"<!--.*?-->|<(script|style)\b.*?</\1>", leer, s, flags=re.S)
    sicht = re.sub(r"<[^>]*>", leer, sicht)
    for m in KLAMMER.finditer(sicht):
        yield zeile(m.start()), "Offene Angabe", html.unescape(m[0])
    for m in UNFERTIG.finditer(sicht):
        yield zeile(m.start()), "Unfertig", sicht[m.start():m.start() + 60]


def einrichten():
    ziel = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").decode().strip()) / "hooks" / "pre-push"
    if ziel.exists() and "_tools/freigabe.py" not in ziel.read_text(encoding="utf-8"):
        raise SystemExit(f"Es gibt schon einen anderen pre-push-Hook: {ziel}")
    ziel.write_text(HOOK, encoding="utf-8", newline="\n")
    ziel.chmod(0o755)
    print(f"Push-Schutz eingerichtet: {ziel}")


def main():
    if "--einrichten" in sys.argv:
        return einrichten()
    commit = sys.argv[sys.argv.index("--commit") + 1] if "--commit" in sys.argv else None
    n = gesehen = 0
    for name, s in dateien(commit):
        gesehen += 1
        for z, art, text in pruefe(name, s):
            n += 1
            print(f"{name}:{z}: {art}: {' '.join(text.split())[:80]}")
    if not gesehen:
        raise SystemExit("Freigabe: keine Dateien gefunden")
    print(f"Freigabe: {n} Befund(e), nicht veröffentlichen" if n else f"Freigabe: {gesehen} Dateien ohne Befund")
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
