# -*- coding: utf-8 -*-
"""12/17 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1216', 'store_1216', 'var_1216', 'sess_1216', 'sess_source_1216', 'hourly_sales_1216', 'hourly_sess_1216',
           'orders_by_product_1215_1216', 'orders_7d_1210_1216', 'multi_orders_1216', 'lp_1216', 'lp_1209_1215',
           'utm_camp_1216', 'utm_camp_1210_1216', 'utm_cat_prod_1216', 'utm_cat_prod_1210_1216', 'utm_content_nano_1216', 'utm_content_1216']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/17 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('286fd70c2dcc22b584a886a6b2b4f8fcdab9c4a9962c2b5da36cdc91dc0b1feb', 'meta_adv_1216_raw.json', S),
 ('415bed8b021c84e319111d2e58d943c15020d40d12ab49d7f8191c8f17b9cd48', 'meta_adv_1215_raw.json', S),
 ('ec4c310bb24519e20176c745ce9a3d09ad40131fb246aad297251ad074cbacf1', 'meta_acct_1215_1216_raw.json', S),
 ('7bb2a5600e8e249d7dff56bd63c4718a8cb8c58731bdd4348ace22d4c550c5bf', 'meta_hourly_1216_raw.json', S),
 ('1c0e5f682abb4a50f7d96f3dbc60db41c92025ac77ffa25f70a90fa45a02dea3', 'budgets_1217_raw.json', S),
 ('515f9be18e680a55dc1b2e31543134311c0ca619662c56916fa7af74e089c9c3', 'meta_camp_7d_1210_1216_raw.json', S),
 ('75fcc7be2471c14ef57b793f691a62f3fc23bd4743c42ad1815ee9cf02855edf', 'meta_camp_1215_1216_raw.json', S),
 ('We8ktaEPWaGBYQgLGrSD9X4GpJB8J6CV', 'campaigns_enabled_1217_raw.json', S),
 ('VqZ7n8xJi_bZqzTzeNBTuSD5bFebvMLa', 'meta_history_1216utc_0010_raw.json', S),
 ('"b7":{"count":12,"precision":"EXACT"},"b8":{"count":2', 'bands_vip_1216_raw.json', G),
 ('{"data":{"utm_day_1216":{"parseErrors"', 'extras_1216_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
import csv, io
for d in ('1215', '1216'):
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
fn = 'meta_history_1216utc_0010_raw.json'
h = json.load(open(fn, encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
vals = {x.get(k) for x in h['data']['data']['results']['platform_change_list'] for k in ('actor_name', 'user_email')}
assert vals <= {'Meta', 'ユーザー'}, 'names left'
raw = open(fn, encoding='utf-8').read(); assert '\u5897' not in raw
ex = json.load(open('extras_1216_raw.json', encoding='utf-8'))['data']
for k, v in ex.items(): assert v['parseErrors'] == [], (k, v['parseErrors'])
json.dump({'data': {'utm_day_1216': ex['utm_day_1216']}}, open('utm_day_1216_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
import shutil
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-1797433488704-8nw0uf.txt', 'night_hourly_0010_raw.json')
n = json.load(open('night_hourly_0010_raw.json', encoding='utf-8'))['data']; print('night', list(n.keys()), len(n['s']['tableData']['rows']), len(n['h']['tableData']['rows']), len(n['od']['nodes']))
for k in ('t1215','c1215','t1216','c1216','d1216'): print(k, n[k])
print('history names ok', len(h['data']['data']['results']['platform_change_list']))
