import re
from common import *
URL = "https://app.bot.or.th/BTWS_STAT/statistics/BOTWEBSTAT.aspx?language=ENG&reportID=921"
html = fetch(URL).decode("utf-8", "ignore")
text = re.sub(r"<[^>]+>", "|", html); text = re.sub(r"\|\s*\|*", "|", text)
upd = re.search(r"Last Updated\s*:\s*(\d+ \w+ \d{4})", text)
import datetime
pub = datetime.datetime.strptime(upd.group(1), "%d %b %Y").date().isoformat() if upd else ""
months = re.findall(r"\b(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC) (\d{4})( p)?", text)
mm = {k:i+1 for i,k in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}
vol = re.search(r"Volume of transactions[^|]*\|((?:[\d,\.]+\|)+)", text)
val = re.search(r"Value of transactions[^|]*\|((?:[\d,\.]+\|)+)", text)
if not (months and vol and val): raise SystemExit("table structure changed")
vols = vol.group(1).strip("|").split("|"); vals = val.group(1).strip("|").split("|")
rows = []
months = months[-len(vols):]
for (mo, yr, prelim), a, b in zip(months, vols, vals):
    p = f"{yr}-{mm[mo]:02d}"
    n = "preliminary" if prelim else ""
    rows.append(["PromptPay","TH","volume",p,"month",a.replace(",",""),"thousand txns",URL,pub,TODAY,"","BoT PS_PT_018. "+n,"","",""])
    rows.append(["PromptPay","TH","value",p,"month",b.replace(",",""),"THB billion",URL,pub,TODAY,"","BoT PS_PT_018. "+n,"","",""])
write("bot_promptpay", "", rows, URL, "Bank of Thailand statistics (verify terms)")
