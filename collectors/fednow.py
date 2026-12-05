import re
from common import *
PAGE = "https://www.frbservices.org/resources/financial-services/fednow-service-resources/fednow-service-volume-value-statistics/"
html = fetch(PAGE).decode("utf-8", "ignore")
m = re.findall(r'https://www\.frbservices\.org/wp-content/uploads/\d{8}-quarterly-[^"\' ]*fednow-ascii\.txt', html)
if not m: raise SystemExit("ascii file link not found on page; structure changed")
url = sorted(set(m))[-1]
pub = re.search(r'/(\d{4})(\d{2})(\d{2})-quarterly', url); pub = "-".join(pub.groups())
rows = []
for line in fetch(url).decode().splitlines():
    t = re.match(r"\s*(\d{4}):Q(\d)\s+([\d,]+)\s+\S+\s+([\d,]+)", line) or re.match(r"\s*(\d{4}):Q(\d)\s+([\d,]+)\s+\([\d.]+\)\s+([\d,]+)", line)
    if not t: continue
    p = f"{t.group(1)}-Q{t.group(2)}"
    for met, val, unit in (("volume", t.group(3), "txns"), ("value", t.group(4), "USD")):
        rows.append(["FedNow", "US", met, p, "quarter", val.replace(",", ""), unit, url, pub, TODAY, "", "", "", "", ""])
write("fednow", "", rows, url, "US Federal Reserve public data (verify terms)", "ok" if rows else "failed")
