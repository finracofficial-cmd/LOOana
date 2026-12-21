# -*- coding: utf-8 -*-
"""12/22 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1221', 'store_1221', 'var_1221', 'sess_1221', 'sess_source_1221', 'hourly_sales_1221', 'hourly_sess_1221',
           'orders_by_product_1220_1221', 'orders_7d_1215_1221', 'multi_orders_1221', 'lp_1221', 'lp_1214_1220',
           'utm_camp_1221', 'utm_camp_1215_1221', 'utm_cat_prod_1221', 'utm_cat_prod_1215_1221', 'utm_content_nano_1221', 'utm_content_1221']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/22 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('b70d3877a49550e9fae5f404445bf42405afea43692a55eb6426d6a5816bb7d3', 'meta_adv_1221_raw.json', S),
 ('993b87040c21e85063b38029c82b44247e9bd278e7b5d3b547f91220cd1e6131', 'meta_adv_1220_raw.json', S),
 ('69af8489530f91a6cc0f26d036e18ae45951ccbe31510395fc6902201e5b921c', 'meta_acct_1220_1221_raw.json', S),
 ('d08d27dc8028c124df86bf0e646801bd406345b0b7b84dcbcc0bd2a02d259dc8', 'meta_hourly_1221_raw.json', S),
 ('914f9ad39f3c0bb790f02bb2eae745c34a65cfcef7680e8dcb296e8b4e02bd0e', 'budgets_1222_raw.json', S),
 ('ee0c5cfd8c62ed628fb1874f11d3393655cb28befc1160af731e06ee22a81189', 'meta_camp_7d_1215_1221_raw.json', S),
 ('e1a32c4ee0fb74d7822bed9c5998bfd8ef880587fc5309fdae13eb0b5d8a28bc', 'meta_camp_1220_1221_raw.json', S),
 ('HgCpHgpxsugwXaNS5ceVjN8RV3_uhRTc', 'campaigns_enabled_1222_raw.json', S),
 ('KtruSehYXHuv2BTCkEruRaCweNn6etcj', 'meta_history_1221utc_0016_raw.json', S),
 ('c0828e4e1bd9a6a84e49612cc4cb04f090501e3878298ba7f88de798161d228b', 'ad_ranking_1215_1221_raw.json', S),
 ('"b7":{"count":9,"precision":"EXACT"},"b8":{"count":4,"precision":"EXACT"},"b10":{"count":3,"precision":"EXACT"},"t1221"', 'bands_vip_1221_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
import csv, io
for d in ('1220', '1221'):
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
fn = 'meta_history_1221utc_0016_raw.json'
h = json.load(open(fn, encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
vals = {x.get(k) for x in h['data']['data']['results']['platform_change_list'] for k in ('actor_name', 'user_email')}
assert vals <= {'Meta', 'ユーザー'}, 'names left'
raw = open(fn, encoding='utf-8').read(); assert '\u5897' not in raw
import shutil
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/toolu_01UR7pcGYeEn69rSYmvN4XmL.txt', 'extras_1221_raw.json')
ex = json.load(open('extras_1221_raw.json', encoding='utf-8'))['data']
for k, v in ex.items(): assert v['parseErrors'] == [], (k, v['parseErrors'])
json.dump({'data': {'utm_day_1221': ex['utm_day_1221']}}, open('utm_day_1221_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('extras', {k: len(v['tableData']['rows']) for k, v in ex.items()})
