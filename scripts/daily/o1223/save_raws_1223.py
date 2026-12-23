# -*- coding: utf-8 -*-
"""12/24 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1223', 'store_1223', 'var_1223', 'sess_1223', 'sess_source_1223', 'hourly_sales_1223', 'hourly_sess_1223', 'orders_by_product_1222_1223', 'orders_7d_1217_1223', 'multi_orders_1223', 'lp_1223', 'lp_1216_1222', 'utm_camp_1223', 'utm_camp_1217_1223', 'utm_cat_prod_1223', 'utm_cat_prod_1217_1223', 'utm_content_nano_1223', 'utm_content_1223']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/24 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('1602c372ed08fff46288c972d8d3226c9873a388108c31fd737a2e6dcd6997e9', 'meta_adv_1223_raw.json', S),
 ('45c3d1d85478c7ca8b3f1926bcf5f3348cba6932893040af548d462d0ced59c1', 'meta_adv_1222_raw.json', S),
 ('e3c3a2c0b1875934c903f77440a31db8658c3b0f8fc49fc617fc4cd028451f15', 'meta_acct_1222_1223_raw.json', S),
 ('78e0594cb01cbfb921666e98730f0cdc5bd646ed5250a1287f87953777ef2ae9', 'meta_hourly_1223_raw.json', S),
 ('93826d3001ed5cbe7f95cbf2454b223cf3a51a6cd97ebf0378e8e0be7930b8ba', 'meta_adset_hour_1223_raw.json', S),
 ('e5b38c81576b0b9d60e925158d580a9057c9575c4a07a040c0f6cfbb089f881b', 'budgets_1224_raw.json', S),
 ('d8a32804e7826c9295f4c877c80f9960afc574dda9293945c551573c58542db2', 'meta_camp_7d_1217_1223_raw.json', S),
 ('2d9946810308dbbf4fa24e34fa9adeadddbb53155f96cc60569d2e6e36d1974a', 'meta_camp_1222_1223_raw.json', S),
 ('YS9RuRE8Lj6CKyYKM3h3LckFfuCUjga4', 'campaigns_enabled_1224_raw.json', S),
 ('yC5r6bW9iMzfhCDDqQYCUzCRTzYsFfxP', 'meta_history_1223utc_0005_raw.json', S),
 ('d6d3a00e2df162e9a1aeea03885f354f91e2ab87e4eb240dc3d92a9cf9c0fcbf', 'ad_ranking_1217_1223_raw.json', S),
 ('"b7":{"count":5,"precision":"EXACT"},"b8":{"count":2,"precision":"EXACT"},"b10":{"count":1,"precision":"EXACT"},"t1223"', 'bands_vip_1223_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
import csv, io
for d in ('1222', '1223'):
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
fn = 'meta_history_1223utc_0005_raw.json'
h = json.load(open(fn, encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
vals = {x.get(k) for x in h['data']['data']['results']['platform_change_list'] for k in ('actor_name', 'user_email')}
assert vals <= {'Meta', 'ユーザー'}, 'names left'
raw = open(fn, encoding='utf-8').read(); assert '\u5897' not in raw
import shutil
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/toolu_01WrzpJbuoyYyRZLdiUNNoeG.txt', 'extras_1223_raw.json')
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-xplwoqdtopxn.txt', 'adset_profit_1102_1223_raw.json')
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-vczrwwljfbdl.txt', 'fafp_1222_1223_raw.json')
ex = json.load(open('extras_1223_raw.json', encoding='utf-8'))['data']
for k, v in ex.items(): assert v['parseErrors'] == [], (k, v['parseErrors'])
json.dump({'data': {'utm_day_1223': ex['utm_day_1223']}}, open('utm_day_1223_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('extras', {k: len(v['tableData']['rows']) for k, v in ex.items()})
