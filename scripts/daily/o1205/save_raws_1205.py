# -*- coding: utf-8 -*-
"""12/06 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/05 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1205', 'store_1205', 'var_1205', 'sess_1205', 'sess_source_1205', 'hourly_sales_1205', 'hourly_sess_1205',
           'orders_by_product_1204_1205', 'orders_7d_1129_1205', 'multi_orders_1205', 'lp_1205', 'lp_1128_1204']
res = {}; qry = {}
def walk(o):
    if isinstance(o, dict):
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
    elif isinstance(o, str):
        if o.startswith('{"data":{') and '"parseErrors"' in o[:200]:
            try: d = json.loads(o)['data']
            except Exception: return
            for k, v in d.items():
                if k in ALIASES and isinstance(v, dict) and 'tableData' in v: res[k] = v
        elif 'shopifyqlQuery(query: "' in o and o.lstrip().startswith('{'):
            for m in re.finditer(r'(\w+): shopifyqlQuery\(query: "((?:[^"\\]|\\.)*)"\)', o):
                if m.group(1) in ALIASES: qry[m.group(1)] = m.group(2)
for line in open(src, encoding='utf-8', errors='replace'):
    if 'shopifyqlQuery' not in line and 'parseErrors' not in line: continue
    try: walk(json.loads(line))
    except Exception: pass
bad = 0
for a in ALIASES:
    assert a in res and a in qry, ('not found', a, a in res, a in qry)
    v = res[a]; assert v['parseErrors'] == [], (a, v['parseErrors'])
    cols = v['tableData']['columns']; names = [c['name'] for c in cols]
    rows = [['' if r[n] is None else str(r[n]) for n in names] for r in v['tableData']['rows']]
    assert all(set(r) == set(names) for r in v['tableData']['rows']), a
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/06 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('e68e1c0af8161faa62f4656cc6ec1670fd2dff08aeb15ae7501ba7d0c1808af6', 'meta_ad_1204_raw.json', S),
 ('e89fb1e5b8be1885c78512803b87f63104019a46086897e44c309554034488e8', 'meta_ad_1205_raw.json', S),
 ('1d3ec3894a8f218c11fafb2075028dc2e4f6c77808e6dc4766dcc4c0ac7c2a10', 'meta_hourly_1205_raw.json', S),
 ('4e89fbacd5e60e19e79104cc64b0455e4e18584115d1ee92b7701e75cd4ec506', 'budgets_1206_raw.json', S),
 ('b64a0f4be48d5e2479c37fc30d2e119549997b5d24e83ed1a66e7a6873940bd2', 'meta_camp_7d_1129_1205_raw.json', S),
 ('fFWEDRcCwWYLmR9RM95ATJ349Uyu4zEu', 'campaigns_enabled_1206_raw.json', S),
 ('qybC5RchhBR5DRUxNLM6tsXAYuYhTAf8', 'meta_history_1205utc_0005_raw.json', S),
 ('"b7":{"count":10,"precision":"EXACT"},"b8":{"count":2', 'bands_vip_1205_raw.json', G),
]
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
