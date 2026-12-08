# -*- coding: utf-8 -*-
"""12/09 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1208', 'store_1208', 'var_1208', 'sess_1208', 'sess_source_1208', 'hourly_sales_1208', 'hourly_sess_1208',
           'orders_by_product_1207_1208', 'orders_7d_1202_1208', 'multi_orders_1208', 'lp_1208', 'lp_1201_1207',
           'utm_camp_1208', 'utm_camp_1202_1208', 'utm_cat_prod_1208', 'utm_cat_prod_1202_1208', 'utm_content_nano_1208', 'utm_content_1208']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/09 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('2026-12-07,W固定スマホ車載ホルダー,W固定スマホ車載ホルダー,A,5965,1990', 'meta_ad_1207_raw.json', S),
 ('633794b1816ee5a8f9e8ec47b987a570d1b8762849d5c459e6b965ac72100dcb', 'meta_ad_1208_raw.json', S),
 ('3180b61a8e6232a68c3e83dae31b8f5c6fde5ac9719d1b9af0650f2ebe788854', 'meta_hourly_1208_raw.json', S),
 ('c776c6fd101e2fbbcc9d654cc326edc4fa095faf6b6410d25b302668ab349573', 'budgets_1209_raw.json', S),
 ('4c514b23440a4d7ea834f52e76049444d26d1722148896d90207c5fef063bd89', 'meta_camp_7d_1202_1208_raw.json', S),
 ('su8LTLFHhuVDe5MnHnWTSuDwLC8c_SRN', 'campaigns_enabled_1209_raw.json', S),
 ('che7kDzuHCeeMzZrAkHwGZCkXTTqF7Fb', 'meta_history_1208utc_0005_raw.json', S),
 ('"b7":{"count":7,"precision":"EXACT"},"b8":{"count":2', 'bands_vip_1208_raw.json', G),
]
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
