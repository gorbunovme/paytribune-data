"""Shared helpers: raw CSV schema + manifest. Python 3.9+, stdlib only."""
import csv, gzip, hashlib, json, os, datetime, urllib.request, sys
COLS = ["system","country","metric","period","period_type","value","unit","source_url",
        "source_pub_date","retrieved_at","flag","note","metric_code","metric_label","group"]
FLAGS = {"", "GAP", "PUBDATE_NS", "REVISED", "SECONDARY"}
PERIOD_TYPES = {"month", "quarter", "year", "point"}
OUT = os.environ.get("DATA_DIR", "data/raw")
TODAY = datetime.date.today().isoformat()

def fetch(url, timeout=120, retries=3):
    last = None
    for _ in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 PayTribuneDataBot"})
            return urllib.request.urlopen(req, timeout=timeout).read()
        except Exception as e:
            last = e
    raise RuntimeError(f"fetch failed {url}: {last}")

def validate(row):
    assert len(row) == len(COLS), row
    d = dict(zip(COLS, row))
    assert d["flag"] in FLAGS, d
    assert d["period_type"] in PERIOD_TYPES, d
    assert d["source_url"].startswith("http"), d
    float(d["value"])
    return True

def write(source, chunk, rows, url, license_, status="ok"):
    """rows: lists in COLS order. Writes data/raw/<source>/<date>[_chunk].csv.gz and updates manifest.json."""
    for r in rows: validate(r)
    d = os.path.join(OUT, source); os.makedirs(d, exist_ok=True)
    name = f"{TODAY}{('_'+chunk) if chunk else ''}.csv.gz"
    path = os.path.join(d, name)
    with gzip.open(path, "wt", newline="") as f:
        w = csv.writer(f); w.writerow(COLS); w.writerows(rows)
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    mp = os.path.join(d, "manifest.json")
    m = json.load(open(mp)) if os.path.exists(mp) else {"source": source, "files": []}
    m["files"] = [x for x in m["files"] if x["name"] != name]
    periods = sorted({r[3] for r in rows})
    m["files"].append({"name": name, "rows": len(rows), "sha256": sha, "last_period": periods[-1] if periods else None})
    m.update({"rows": sum(x["rows"] for x in m["files"]), "retrieved_at": TODAY, "license": license_,
              "url": url, "status": status, "sha256": hashlib.sha256(json.dumps(m["files"], sort_keys=True).encode()).hexdigest(),
              "last_period": max((x["last_period"] or "" for x in m["files"]), default=None)})
    json.dump(m, open(mp, "w"), indent=1)
    print(source, chunk, len(rows), "rows ->", path)
