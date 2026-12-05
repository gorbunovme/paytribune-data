import json, collections, sys
from common import *
U = "https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata/EstatisticasTransacoesPix(Database=@Database)?@Database='{db}'&$format=json&$top=2000000"
PUB = "https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/aplicacao#!/recursos/EstatisticasTransacoesPix"
# Each Database snapshot returns ~14 months; walk back in 12-month steps to cover history.
import datetime
t = datetime.date.today().replace(day=1) - datetime.timedelta(days=1)   # previous month
last = f"{t.year}{t.month:02d}"
dbs = [last] + [str(t.year - i) + f"{t.month:02d}" for i in range(1, int(os.environ.get('PIX_YEARS','6')))]
q, v = collections.Counter(), collections.Counter()
for db in dbs:
    try: data = json.loads(fetch(U.format(db=db), timeout=300, retries=2))["value"]
    except Exception as e: print("skip", db, e, file=sys.stderr); continue
    sq, sv = collections.Counter(), collections.Counter()
    for x in data: sq[x["AnoMes"]] += x["QUANTIDADE"]; sv[x["AnoMes"]] += x["VALOR"]
    for m in sq: q[m], v[m] = sq[m], sv[m]  # latest snapshot wins
rows = []
for m in sorted(q):
    p = f"{str(m)[:4]}-{str(m)[4:]}"
    for met, val, unit in (("volume", q[m]/1e6, "million txns"), ("value", v[m]/1e9, "BRL billion")):
        rows.append(["Pix", "BR", met, p, "month", round(val, 3), unit, PUB, "", TODAY, "PUBDATE_NS",
                     "sum over rows of EstatisticasTransacoesPix; API exposes no publication date", "", "", ""])
write("pix", "", rows, PUB, "BCB open data (Dados Abertos, CC BY 4.0 per dadosabertos.bcb.gov.br; verify)", "ok" if rows else "failed")
