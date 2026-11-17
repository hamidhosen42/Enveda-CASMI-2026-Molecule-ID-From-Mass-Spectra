"""Merge the collected resource lists into one deduplicated dataset and render the atlas page."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(os.path.dirname(HERE), "res")
items, seen = [], set()


def norm(u):
    return re.sub(r"[/#?]+$", "", u.strip().lower().replace("http://", "https://").replace("www.", ""))


for f in ["github", "papers", "huggingface", "databases", "kaggle"]:
    p = os.path.join(RES, f + ".json")
    if not os.path.exists(p):
        print("missing", f); continue
    for d in json.load(open(p)):
        u = d.get("url") or ""
        if not u.startswith("http") or norm(u) in seen:
            continue
        seen.add(norm(u))
        meta = []
        if d.get("stars"): meta.append(f"★ {d['stars']}")
        if d.get("venue"): meta.append(str(d["venue"]))
        if d.get("authors"): meta.append(str(d["authors"]))
        if d.get("kind") and d.get("source") == "Hugging Face": meta.append(d["kind"])
        if d.get("license"): meta.append(str(d["license"]))
        if d.get("score") is not None: meta.append(f"LB {d['score']}")
        if d.get("votes"): meta.append(f"{d['votes']} votes")
        try: yr = int(d.get("year")) if d.get("year") else None
        except (TypeError, ValueError): yr = None
        try: tier = int(d.get("tier") or 3)
        except (TypeError, ValueError): tier = 3
        items.append(dict(title=str(d.get("title") or u), url=u, source=d.get("source") or f, topic=d.get("topic") or "",
                          year=yr, tier=tier, description=str(d.get("description") or ""), why=str(d.get("why") or ""),
                          meta=" · ".join(meta), rank=(d.get("stars") or 0) + 1000 * (d.get("score") or 0) + (d.get("votes") or 0)))
data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
html = open(os.path.join(HERE, "template.html")).read().replace("__DATA__", data)
open(os.path.join(HERE, "ms-ms-atlas.html"), "w").write(html)
from collections import Counter
print(len(items), Counter(i["source"] for i in items), Counter(i["tier"] for i in items))
