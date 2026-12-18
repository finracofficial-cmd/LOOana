# -*- coding: utf-8 -*-
"""12/19 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1218', 'store_1218', 'var_1218', 'sess_1218', 'sess_source_1218', 'hourly_sales_1218', 'hourly_sess_1218',
           'orders_by_product_1217_1218', 'orders_7d_1212_1218', 'multi_orders_1218', 'lp_1218', 'lp_1211_1217',
           'utm_camp_1218', 'utm_camp_1212_1218', 'utm_cat_prod_1218', 'utm_cat_prod_1212_1218', 'utm_content_nano_1218', 'utm_content_1218']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/19 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('21332cce5be05923846a17623f42041d1364cc72ce9e0bb0a5ef90bfe8a05f42', 'meta_adv_1218_raw.json', S),
 ('58c61cb70b4d8d4b7fec2e32394ab1c2b401cc6a15c16210bcacda395f04227b', 'meta_adv_1217_raw.json', S),
 ('a0a5474fe798014ee00cd5151790addc68a0486d5956f422db02fea8179df58a', 'meta_acct_1217_1218_raw.json', S),
 ('16df3b6f5b79aef0d11f2f857f99baa307536a88c7a63fc04a2bc7abf62b0b4e', 'meta_hourly_1218_raw.json', S),
 ('414bfa5082a0c50da0364da8b7be574b19ed61e55743d805eb887aad03eb7a8e', 'budgets_1219_raw.json', S),
 ('6e48718bc30de82f650af533639ffada05cb5398c67c30a8d4ceddc357eb74fc', 'meta_camp_7d_1212_1218_raw.json', S),
 ('b7abe0873b04c7bcfaeba8941f670adf90eb8a5ad7997b692e4dbb9eb775581b', 'meta_camp_1217_1218_raw.json', S),
 ('iTxTtdVfDfP9PMwyBQaj83_uTCJ_KkMA', 'campaigns_enabled_1219_raw.json', S),
 ('qkTSfzVA5ts4rATaf3CKSvGZfp5mieu6', 'meta_history_1218utc_0010_raw.json', S),
 ('"b7":{"count":8,"precision":"EXACT"},"b8":{"count":3', 'bands_vip_1218_raw.json', G),
 ('{"data":{"utm_day_1218":{"parseErrors"', 'extras_1218_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
import csv, io
for d in ('1217', '1218'):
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
fn = 'meta_history_1218utc_0010_raw.json'
h = json.load(open(fn, encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
vals = {x.get(k) for x in h['data']['data']['results']['platform_change_list'] for k in ('actor_name', 'user_email')}
assert vals <= {'Meta', 'ユーザー'}, 'names left'
raw = open(fn, encoding='utf-8').read(); assert '\u5897' not in raw
ex = json.load(open('extras_1218_raw.json', encoding='utf-8'))['data']
for k, v in ex.items(): assert v['parseErrors'] == [], (k, v['parseErrors'])
json.dump({'data': {'utm_day_1218': ex['utm_day_1218']}}, open('utm_day_1218_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
