# -*- coding: utf-8 -*-
"""12/21 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1220', 'store_1220', 'var_1220', 'sess_1220', 'sess_source_1220', 'hourly_sales_1220', 'hourly_sess_1220',
           'orders_by_product_1219_1220', 'orders_7d_1214_1220', 'multi_orders_1220', 'lp_1220', 'lp_1213_1219',
           'utm_camp_1220', 'utm_camp_1214_1220', 'utm_cat_prod_1220', 'utm_cat_prod_1214_1220', 'utm_content_nano_1220', 'utm_content_1220']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/21 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('993b87040c21e85063b38029c82b44247e9bd278e7b5d3b547f91220cd1e6131', 'meta_adv_1220_raw.json', S),
 ('f7fb9a4ee205c8870f3897c091b4c1924d1850c63e024e0e55f47f176b3897f1', 'meta_adv_1219_raw.json', S),
 ('ead0ef7e53c5ceb5b3f875453490517f2af8e77121577801a46522a7f8161e02', 'meta_acct_1219_1220_raw.json', S),
 ('77c8f05435c64fc55dd9b54d17a2d4ddca7578897cd00553650596e6f737f55f', 'meta_hourly_1220_raw.json', S),
 ('2d2bce444c7327a11cf513853124c18e7abf1cfb0c50c17828ff2a93ae4a2afc', 'budgets_1221_raw.json', S),
 ('215d1e06d9d0763705f06154195062c5681789f70483fb591b845f11eb576915', 'meta_camp_7d_1214_1220_raw.json', S),
 ('934c1f5f400204bf3d929a1fcae186b978f07e7d18746eb1248689a75eec8d5d', 'meta_camp_1219_1220_raw.json', S),
 ('kDBKQWtmfSzZWxk4Bn5UPynSCu_eNVqu', 'campaigns_enabled_1221_raw.json', S),
 ('Ru2bU8PneVERVFm_jxTZJn39CrwxW5gp', 'meta_history_1220utc_0005_raw.json', S),
 ('"b7":{"count":14,"precision":"EXACT"},"b8":{"count":6,"precision":"EXACT"},"b10":{"count":4,"precision":"EXACT"},"t1220"', 'bands_vip_1220_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
import csv, io
for d in ('1219', '1220'):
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
fn = 'meta_history_1220utc_0005_raw.json'
h = json.load(open(fn, encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
vals = {x.get(k) for x in h['data']['data']['results']['platform_change_list'] for k in ('actor_name', 'user_email')}
assert vals <= {'Meta', 'ユーザー'}, 'names left'
raw = open(fn, encoding='utf-8').read(); assert '\u5897' not in raw
import shutil
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-jglauicpelgl.txt', 'extras_1220_raw.json')
ex = json.load(open('extras_1220_raw.json', encoding='utf-8'))['data']
for k, v in ex.items(): assert v['parseErrors'] == [], (k, v['parseErrors'])
json.dump({'data': {'utm_day_1220': ex['utm_day_1220']}}, open('utm_day_1220_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('extras', {k: len(v['tableData']['rows']) for k, v in ex.items()})
