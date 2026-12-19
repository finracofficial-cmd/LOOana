# -*- coding: utf-8 -*-
"""12/20 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1219', 'store_1219', 'var_1219', 'sess_1219', 'sess_source_1219', 'hourly_sales_1219', 'hourly_sess_1219',
           'orders_by_product_1218_1219', 'orders_7d_1213_1219', 'multi_orders_1219', 'lp_1219', 'lp_1212_1218',
           'utm_camp_1219', 'utm_camp_1213_1219', 'utm_cat_prod_1219', 'utm_cat_prod_1213_1219', 'utm_content_nano_1219', 'utm_content_1219']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/20 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('f7fb9a4ee205c8870f3897c091b4c1924d1850c63e024e0e55f47f176b3897f1', 'meta_adv_1219_raw.json', S),
 ('21332cce5be05923846a17623f42041d1364cc72ce9e0bb0a5ef90bfe8a05f42', 'meta_adv_1218_raw.json', S),
 ('b4eb244bfa6c668d83ce85d70bc8f4af5556c072d45c53278026566777fde8b1', 'meta_acct_1218_1219_raw.json', S),
 ('c5d0d0831021b1eea77cf3979227dabefa8ca2a5fcdfdc6d65f15802a83f308b', 'meta_hourly_1219_raw.json', S),
 ('4e7aed1cff65d0170a2dfd21fab2b9689b8e5faab700f29c51760175e05f3069', 'budgets_1220_raw.json', S),
 ('7592da56a70ced7254a231e0c3dbd1830591222f4e9b773a89f51b94a21d12dc', 'meta_camp_7d_1213_1219_raw.json', S),
 ('d8bdce9957da75258e4e16eaaa469420a472b27fd8fdf6a261012a0614b6220b', 'meta_camp_1218_1219_raw.json', S),
 ('jSDaW7TxbaTSMccv8C2HXz3_SstFaVtP', 'campaigns_enabled_1220_raw.json', S),
 ('R4BJGNYFy56Q3peaMAUpxQmTSKUSEJx6', 'meta_history_1219utc_0005_raw.json', S),
 ('"b7":{"count":16,"precision":"EXACT"},"b8":{"count":4,"precision":"EXACT"},"b10":{"count":2,"precision":"EXACT"},"vip":{"nodes"', 'bands_vip_1219_raw.json', G),
 ('{"data":{"utm_day_1219":{"parseErrors"', 'extras_1219_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
import csv, io
for d in ('1218', '1219'):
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
# 変更履歴: 操作した人の名前・メールは保存しない（Meta 以外は「ユーザー」に置き換える）
fn = 'meta_history_1219utc_0005_raw.json'
h = json.load(open(fn, encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
vals = {x.get(k) for x in h['data']['data']['results']['platform_change_list'] for k in ('actor_name', 'user_email')}
assert vals <= {'Meta', 'ユーザー'}, 'names left'
raw = open(fn, encoding='utf-8').read(); assert '\u5897' not in raw
ex = json.load(open('extras_1219_raw.json', encoding='utf-8'))['data']
for k, v in ex.items(): assert v['parseErrors'] == [], (k, v['parseErrors'])
json.dump({'data': {'utm_day_1219': ex['utm_day_1219']}}, open('utm_day_1219_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
