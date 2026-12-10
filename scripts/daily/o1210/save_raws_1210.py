# -*- coding: utf-8 -*-
"""12/11 01時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1210', 'store_1210', 'var_1210', 'sess_1210', 'sess_source_1210', 'hourly_sales_1210', 'hourly_sess_1210',
           'orders_by_product_1209_1210', 'orders_7d_1204_1210', 'multi_orders_1210', 'lp_1210', 'lp_1203_1209',
           'utm_camp_1210', 'utm_camp_1204_1210', 'utm_cat_prod_1210', 'utm_cat_prod_1204_1210', 'utm_content_nano_1210', 'utm_content_1210']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/11 01時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('b1772eed4781d011cd78b0ecd2eb2ae90e84f4f517b5c29cd14eb00f9dfab2e9', 'meta_adv_1209_raw.json', S),
 ('a4f1d172c8dcd323601c03a3daa809eb8535c0e1b5407a1cb3fd1eb7808b2a74', 'meta_adv_1210_raw.json', S),
 ('efca30673fa2b545ac25570e72733c972d0ef6440f51fc141e9cadcdfdf9a1e4', 'meta_hourly_1210_raw.json', S),
 ('27d9e498d026bb275f35ed804c3772f9517593c7fe0f71fa287a36b6e388aaaa', 'budgets_1211_raw.json', S),
 ('93e9d7d899b291843faeeaa794d5299f1a80985f799b6370a2a9ff17c391e5e1', 'meta_camp_7d_1204_1210_raw.json', S),
 ('sXYP5X2pbhAN_amsU8XgcAqWuhHTqk_8', 'campaigns_enabled_1211_raw.json', S),
 ('wnpsauaDjAHvuamyRjTGaVCDYT8AGrgX', 'meta_history_1210utc_0145_raw.json', S),
 ('"b7":{"count":15,"precision":"EXACT"},"b8":{"count":7', 'bands_vip_1210_raw.json', G),
]
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad

# 広告ごとの取得は 12/11 から ad_id・action_video_view つき（meta_adv_*）。Supermetrics が ad_id を 5列目に並べ替えて返すので、
# これまでのスクリプト（prep・deep は列の位置で読む）用に、もとの10列（date〜purchase）だけの meta_ad_* を機械的に作る。数字は写していない
import csv, io
for d in ('1209', '1210'):
    o = json.load(open(f'meta_adv_{d}_raw.json', encoding='utf-8')); t = o['data']['data'].split('\n')
    head = t[0][t[0].index('{') + 1:t[0].index('}')].split(',')
    assert head == ['date', 'adcampaign_name', 'adset_name', 'ad_name', 'ad_id', 'cost', 'impressions', 'link_clicks', 'landing_page_views', 'offsite_conversions_fb_pixel_add_to_cart', 'offsite_conversions_fb_pixel_purchase', 'action_video_view'], head
    keep = [0, 1, 2, 3, 5, 6, 7, 8, 9, 10]; out = [t[0][:t[0].index('{') + 1] + ','.join(head[i] for i in keep) + '}:']
    for l in t[1:]:
        if not l.strip(): continue
        c = next(csv.reader(io.StringIO(l.strip()))); assert len(c) == 12 and not any(',' in x for x in c), c
        out.append('  ' + ','.join(c[i] for i in keep))
    o2 = json.loads(json.dumps(o)); o2['data']['data'] = '\n'.join(out); o2['data']['requested_field_ids'] = [head[i] for i in keep]
    o2['note'] = f'meta_adv_{d}_raw.json から ad_id と action_video_view の列を除いたもの（列の位置をこれまでと同じにするため）'
    json.dump(o2, open(f'meta_ad_{d}_raw.json', 'w', encoding='utf-8'), ensure_ascii=False); print(f'meta_ad_{d}_raw.json', len(out) - 1, '行')
