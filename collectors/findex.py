import csv, io
from common import *
URL = "https://thedocs.worldbank.org/en/doc/be6615202d1f08a25855c8ac2d615122-0050012025/related/GlobalFindexDatabase2025.csv"
SKIP = {"countrynewwb","codewb","year","regionwb24_hi","incomegroupwb24","group","group2"}
txt = fetch(URL).decode("utf-8-sig")
rows = []
for x in csv.DictReader(io.StringIO(txt)):
    for k, v in x.items():
        if k in SKIP or v in ("", "NA", "."): continue
        try: float(v)
        except ValueError: continue
        rows.append(["Global Findex", x["codewb"], "findex_indicator", x["year"], "year", v, "share (0-1) or count",
                     "https://www.worldbank.org/en/publication/globalfindex/download-data", "2025", TODAY, "", "metric_label GAP: codebook not mapped",
                     k, "", f"{x['group']}:{x['group2']}"])
write("findex", "", rows, URL, "World Bank Open Data terms (CC BY 4.0 expected; verify before publishing)")
