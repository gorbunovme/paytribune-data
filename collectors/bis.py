import csv, io, sys
from common import *
FLOWS = ["CASHLESS","CT1","CT2","DEVICES","INSTITUT","MACRO","PARTICIP","SYSTEMS"]
SKIP = {"TITLE_TS","TITLE","OBS_VALUE","TIME_PERIOD","FREQ","REP_CTY","UNIT_MULT","DECIMALS","OBS_STATUS","OBS_CONF","OBS_PRE_BREAK","TIME_FORMAT","COLLECTION","AVAILABILITY","TABLE","OLD_TABLE"}
LIC = "BIS data terms: https://www.bis.org/terms_conditions.htm (verify before publishing)"
for f in FLOWS:
    ds = "WS_CPMI_" + f
    url = f"https://stats.bis.org/api/v2/data/dataflow/BIS/{ds}/1.0/*?format=csvfilewithlabels"
    txt = fetch(url).decode("utf-8")
    rows = []
    for x in csv.DictReader(io.StringIO(txt)):
        if x["OBS_VALUE"] in ("", "NaN"): continue
        try: v = float(x["OBS_VALUE"]) * 10 ** int(x.get("UNIT_MULT") or 0)
        except ValueError: continue
        code = "|".join(f"{k}={x[k]}" for k in x if k not in SKIP)
        pt = {"A": "year", "Q": "quarter", "M": "month"}.get(x["FREQ"], "year")
        rows.append(["BIS Red Book", x["REP_CTY"], "bis_series", x["TIME_PERIOD"], pt, v, x.get("UNIT_MEASURE",""),
                     "https://data.bis.org/bulkdownload", "", TODAY, "PUBDATE_NS", ds + "; value scaled by UNIT_MULT",
                     code, x.get("TITLE_TS") or x.get("TITLE") or "", ""])
    write("bis", f.lower(), rows, "https://stats.bis.org/api/v2/", LIC)
