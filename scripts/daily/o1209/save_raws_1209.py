# -*- coding: utf-8 -*-
"""12/10 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1209', 'store_1209', 'var_1209', 'sess_1209', 'sess_source_1209', 'hourly_sales_1209', 'hourly_sess_1209',
           'orders_by_product_1208_1209', 'orders_7d_1203_1209', 'multi_orders_1209', 'lp_1209', 'lp_1202_1208',
           'utm_camp_1209', 'utm_camp_1203_1209', 'utm_cat_prod_1209', 'utm_cat_prod_1203_1209', 'utm_content_nano_1209', 'utm_content_1209']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/10 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('2026-12-08,W固定スマホ車載ホルダー,W固定スマホ車載ホルダー,A,6409,1956', 'meta_ad_1208_raw.json', S),
 ('dbb3214a99c01a0e282ac5dc94f7a9a7ed5697098ff57eef7a43ca00f2b7d7df', 'meta_ad_1209_raw.json', S),
 ('cc6bda46c7fbeb4cec8a258d68508eeb5ce90c43a0dabfb75be9eaec8548a62c', 'meta_hourly_1209_raw.json', S),
 ('5ce6a710d9e0510f68d654680884ebf65c2b1a1dd738de16e3541917dded3020', 'budgets_1210_raw.json', S),
 ('b732b5dad32facc9ef80486edc0f2be514c34fb7950611110cbecbcad1851910', 'meta_camp_7d_1203_1209_raw.json', S),
 ('kA_tPY8zipskzzjpV65RN2NbH7bDRegT', 'campaigns_enabled_1210_raw.json', S),
 ('TGZbNf6AQRpeFrDZXzN5aTnXMXh5kgPT', 'meta_history_1209utc_0005_raw.json', S),
 ('"b7":{"count":11,"precision":"EXACT"},"b8":{"count":5', 'bands_vip_1209_raw.json', G),
]
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
