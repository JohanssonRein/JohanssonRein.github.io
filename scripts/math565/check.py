"""Check MATH 565 after pnpm run build. Requires Beautiful Soup."""
from pathlib import Path
from urllib.parse import unquote
from bs4 import BeautifulSoup
import re

here = Path(__file__).resolve().parent
dist = here.parents[1] / "dist"
source = (here / "main.tex").read_text(encoding="utf8")
docs = {}
for path in [dist / "notes/functional", *sorted((dist / "posts").glob("math565-*"))]:
    docs[f"/{path.relative_to(dist).as_posix()}/"] = BeautifulSoup((path / "index.html").read_bytes(), "html.parser")
for url, doc in docs.items():
    menu = doc.select_one('nav[aria-label="MATH 565"]')
    assert menu and len(menu.select("a")) == 10 and len(menu.select(".pending")) == 4
    if url.startswith("/posts/"):
        assert menu.select_one('[aria-current="page"]')["href"] == url
    for a in menu.select("a") + doc.select("#chapter a"):
        target, _, anchor = a["href"].partition("#")
        assert target in docs and (not anchor or docs[target].find(id=anchor)), a
    for img in doc.select(".reading-list img"):
        assert (dist / unquote(img["src"]).lstrip("/")).is_file()
    assert not doc.select(".katex-error,details.proof[open]")
def count(selector):
    return sum(len(doc.select(selector)) for doc in docs.values())
for kind in ["definition","theorem","proposition","lemma","corollary"]:
    assert count("section."+kind) == source.count(r"\begin{"+kind+"}")
assert count("details.proof") == 14 and count(".unfinished") == 1
assert count("#chapter aside") == 3
assert "/posts/math565-" not in (dist / "posts/index.html").read_text(encoding="utf8")
print(len(docs)-1, "posts,", count(".katex"), "formulas,", count("section.statement"), "statements")
