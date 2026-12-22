# -*- coding: utf-8 -*-
"""12/23 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1222', 'store_1222', 'var_1222', 'sess_1222', 'sess_source_1222', 'hourly_sales_1222', 'hourly_sess_1222',
           'orders_by_product_1221_1222', 'orders_7d_1216_1222', 'multi_orders_1222', 'lp_1222', 'lp_1215_1221',
           'utm_camp_1222', 'utm_camp_1216_1222', 'utm_cat_prod_1222', 'utm_cat_prod_1216_1222', 'utm_content_nano_1222', 'utm_content_1222']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/23 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('7b0c2b3d8046f2e9e023b175a84b31effce77ae56b71df7b325ae4d4980c1c8e', 'meta_adv_1222_raw.json', S),
 ('75b3789b52b86a09e92c4bd3c9f5b0c9aa9c0786dac90f421f69998f1bd824fb', 'meta_adv_1221_raw.json', S),
 ('cb700f0d600442fae6015332a82644a85a5a989be1860c7d996d7f2c04d0409b', 'meta_acct_1221_1222_raw.json', S),
 ('5462ff1c918c7c6988c1583a3714dcd54c8a46b3d7dfd477a46ff025f9d4fea2', 'meta_hourly_1222_raw.json', S),
 ('d8b488ebc070204138633a81d8163d277425ba0997ee7aa7c1b68597e3938772', 'budgets_1223_raw.json', S),
 ('9291bda4a7ecaa9733b880e788ad53bc3ca66f412dca3101e164f58198573746', 'meta_camp_7d_1216_1222_raw.json', S),
 ('863af161663e135c5557f5db6811e8dc33efdc11bc7a36f2b22f15e5dab36eb2', 'meta_camp_1221_1222_raw.json', S),
 ('VeUyxNiVa7PwR_fibxjXR4pZV2RzhRJm', 'campaigns_enabled_1223_raw.json', S),
 ('R_2V7sMMkBvbX5JagGata6bxVkTF237E', 'meta_history_1222utc_0010_raw.json', S),
 ('19f500ee3911e0e968239d850afde78699c050e9fb5fdbc65d3b3ff95181e251', 'ad_ranking_1216_1222_raw.json', S),
 ('"b7":{"count":11,"precision":"EXACT"},"b8":{"count":2,"precision":"EXACT"},"b10":{"count":1,"precision":"EXACT"},"t1222"', 'bands_vip_1222_raw.json', G),
 ('{"fa":{"parseErrors":[]', 'fafp_1221_1222_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
import csv, io
for d in ('1221', '1222'):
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
fn = 'meta_history_1222utc_0010_raw.json'
h = json.load(open(fn, encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
vals = {x.get(k) for x in h['data']['data']['results']['platform_change_list'] for k in ('actor_name', 'user_email')}
assert vals <= {'Meta', 'ユーザー'}, 'names left'
raw = open(fn, encoding='utf-8').read(); assert '\u5897' not in raw
import shutil
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/toolu_01RUoRpfFZ62YhryqGTXfLTB.txt', 'extras_1222_raw.json')
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-knbmrdnbdiun.txt', 'adset_profit_1102_1222_raw.json')
ex = json.load(open('extras_1222_raw.json', encoding='utf-8'))['data']
for k, v in ex.items(): assert v['parseErrors'] == [], (k, v['parseErrors'])
json.dump({'data': {'utm_day_1222': ex['utm_day_1222']}}, open('utm_day_1222_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('extras', {k: len(v['tableData']['rows']) for k, v in ex.items()})
