# Pay Tribune collectors (tier A)
Stdlib-only Python 3.9+. Layout: put this folder as `collectors/` in the repo; output goes to `data/raw/<source>/<YYYY-MM-DD>[_chunk].csv.gz` plus `manifest.json` per source (source, files[{name,rows,sha256,last_period}], rows, sha256, retrieved_at, license, url, status, last_period).
Columns: system,country,metric,period,period_type,value,unit,source_url,source_pub_date,retrieved_at,flag,note,metric_code,metric_label,group. flag in {"",GAP,PUBDATE_NS,REVISED,SECONDARY}.
Sources: bis (8 WS_CPMI flows, one chunk each), findex, pix (BCB Olinda, walks back 6 snapshots, ~5 min), fednow, bot_promptpay.
Run: `DATA_DIR=data/raw sh run_all.sh [weekly]`. A collector exits non-zero if page structure changed (fednow, bot_promptpay) so CI shows the failure; pix marks status=failed if no rows.
Licenses in manifests are placeholders marked "verify": confirm terms before publishing.
Known gaps: Findex metric_label (codebook not mapped); BIS/Olinda give no publication date (PUBDATE_NS); PromptPay shows only 6 recent months per request (history needs date selector, TODO); UPI and Pay.UK block plain HTTP (403) and need the browser route, not included here.
