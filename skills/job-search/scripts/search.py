"""Run JobSpy searches: search.py <out.json> <hours_old> <searches.json>

searches.json is a list of {"name", "search_term", "location", "distance"?, "is_remote"?, "results_wanted"?}.
Writes one flat list of postings (with a "query" field) to out.json. Run with:
  uv run -q --no-project --with "python-jobspy @ git+https://github.com/speedyapply/JobSpy.git@fda080a373e8226f3fd60635323f5da9af9892b1" python -I search.py ...
"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from jobspy import scrape_jobs

out, hours, searches = sys.argv[1], int(sys.argv[2]), json.load(open(sys.argv[3]))


def run(s):
    kw = {k: v for k, v in s.items() if k != "name"}
    kw.setdefault("results_wanted", 15)
    try:
        df = scrape_jobs(site_name=["indeed", "linkedin"], hours_old=hours, country_indeed="USA",
                         linkedin_fetch_description=True, description_format="markdown", **kw)
    except Exception as e:
        print(s["name"], "FAILED", repr(e)[:200], file=sys.stderr)
        return []
    print(s["name"], len(df), df["site"].value_counts().to_dict() if len(df) else {}, file=sys.stderr)
    rows = []
    for r in df.to_dict(orient="records"):
        r = {k: (None if isinstance(v, float) and v != v else v) for k, v in r.items()}
        r["query"] = s["name"]
        rows.append(r)
    return rows


with ThreadPoolExecutor(max_workers=3) as ex:
    rows = [r for batch in ex.map(run, searches) for r in batch]

seen, uniq = set(), []
for r in rows:
    key = (str(r.get("company")).lower(), str(r.get("title")).lower())
    if key not in seen:
        seen.add(key)
        uniq.append(r)
json.dump(uniq, open(out, "w"), default=str)
print("total", len(uniq), "unique of", len(rows), file=sys.stderr)
