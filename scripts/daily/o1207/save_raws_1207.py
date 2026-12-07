# -*- coding: utf-8 -*-
"""12/08 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/07 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1207', 'store_1207', 'var_1207', 'sess_1207', 'sess_source_1207', 'hourly_sales_1207', 'hourly_sess_1207',
           'orders_by_product_1206_1207', 'orders_7d_1201_1207', 'multi_orders_1207', 'lp_1207', 'lp_1130_1206',
           'utm_camp_1207', 'utm_camp_1201_1207', 'utm_cat_prod_1207', 'utm_cat_prod_1201_1207', 'utm_content_nano_1207', 'utm_content_1207']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/08 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('2026-12-06,W固定スマホ車載ホルダー,W固定スマホ車載ホルダー,A,7139', 'meta_ad_1206_raw.json', S),
 ('87781340d4f5a49a778c725eeff10d4723de1a529f28f9e718e57bdf4c812b0d', 'meta_ad_1207_raw.json', S),
 ('3f07fe31b223837f5dcb16bb9dd4789eab489137ebc5aaaf0b834f2a7a07829e', 'meta_hourly_1207_raw.json', S),
 ('fefd1ffc80efc8c7136603ee887d7f93e3228243611e36c0d8fabebf6236f2fd', 'budgets_1208_raw.json', S),
 ('ef8a17b0b54d5e3cfb88b354b91a12b4c6638ca426911d3dd80166ab9d958587', 'meta_camp_7d_1201_1207_raw.json', S),
 ('tASEZCW8kPgh5_ZFTfa93ak8uzzsCgE2', 'campaigns_enabled_1208_raw.json', S),
 ('MnftPGahmkVEpYwrfWauasNkaab2Juun', 'meta_history_1207utc_0001_raw.json', S),
 ('"b7":{"count":14,"precision":"EXACT"},"b8":{"count":6', 'bands_vip_1207_raw.json', G),
]
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
