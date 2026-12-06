# -*- coding: utf-8 -*-
"""12/07 07時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1206', 'store_1206', 'var_1206', 'sess_1206', 'sess_source_1206', 'hourly_sales_1206', 'hourly_sess_1206',
           'orders_by_product_1205_1206', 'orders_7d_1130_1206', 'multi_orders_1206', 'lp_1206', 'lp_1129_1205',
           'utm_camp_1206', 'utm_camp_1130_1206', 'utm_cat_prod_1206', 'utm_cat_prod_1130_1206', 'utm_content_nano_1206', 'utm_content_1206']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/07 07時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('A,7583,2702,88,86,2,1', 'meta_ad_1205_raw.json', S),
 ('b74eebe88391af2ef1df45902429135bb206bfb862bbf63c017641209ffab10a', 'meta_ad_1206_raw.json', S),
 ('bad49c9b4fd636ca0b68b6bd56e6404bfea8724ab6136a403c2f5e19becdd23a', 'meta_hourly_1206_raw.json', S),
 ('df7ca6aa234b7225e51481a9ad49b52e67e1e807341c3fd6f15b8c199ca95a47', 'budgets_1207_raw.json', S),
 ('da17275e793e38fe189deef2c1b73dacd99a790dabbbd472feea433836a688d4', 'meta_camp_7d_1130_1206_raw.json', S),
 ('mqEK_hBNSLGMSYYbV3hWDgRCLTCA9RHT', 'campaigns_enabled_1207_raw.json', S),
 ('EmbTBuk3u9Tuk3Azs42Scexz_Y9uYzua', 'meta_history_1206utc_0705_raw.json', S),
 ('"b7":{"count":13,"precision":"EXACT"},"b8":{"count":4', 'bands_vip_1206_raw.json', G),
]
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
