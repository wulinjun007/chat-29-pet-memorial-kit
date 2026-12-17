# -*- coding: utf-8 -*-
import json, pathlib
from _sets import SETS, THEMES, EMOTIONS, LAYOUT_NAMES
H = pathlib.Path(__file__).parent
def build():
    rows = [dict(id=a, theme=b, title=c, comp=d, focus=list(e), layout=f, texts=list(g)) for a, b, c, d, e, f, g in SETS]
    assert len(rows) == 30 and len({r["id"] for r in rows}) == 30
    for t in THEMES: assert sum(r["theme"] == t for r in rows) == 6, t
    (H / "data").mkdir(exist_ok=True)
    s = json.dumps(rows, ensure_ascii=False, indent=0)
    (H / "data/sets.json").write_text(s, encoding="utf-8")
    (H / "data/sets.js").write_text("window.PM_SETS = " + s + ";\n", encoding="utf-8")
    return rows
if __name__ == "__main__": print(len(build()))
