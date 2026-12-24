# -*- coding: utf-8 -*-
"""12/25 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1224', 'store_1224', 'var_1224', 'sess_1224', 'sess_source_1224', 'hourly_sales_1224', 'hourly_sess_1224', 'orders_by_product_1223_1224', 'orders_7d_1218_1224', 'multi_orders_1224', 'lp_1224', 'lp_1217_1223', 'utm_camp_1224', 'utm_camp_1218_1224', 'utm_cat_prod_1224', 'utm_cat_prod_1218_1224', 'utm_content_nano_1224', 'utm_content_1224']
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
TR = '/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/'
for k, v in json.load(open(TR + 'mcp-Shopify-graphql_query-hmmxkghxqyqg.txt', encoding='utf-8'))['data'].items():
    if k in ALIASES: res[k] = v
bad = 0
for a in ALIASES:
    assert a in res and a in qry, ('not found', a, a in res, a in qry)
    v = res[a]; assert v['parseErrors'] == [], (a, v['parseErrors'])
    cols = v['tableData']['columns']; names = [c['name'] for c in cols]
    rows = [['' if r[n] is None else str(r[n]) for n in names] for r in v['tableData']['rows']]
    assert all(set(r) == set(names) for r in v['tableData']['rows']), a
    rows = [r for r in rows if not any('/checkouts/' in x for x in r)]
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/25 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('67e1b13d6f4eeff8a230a59653e4afad2faefc5259b2bf58e0e337cb9cfcdf20', 'meta_adv_1224_raw.json', S),
 ('73b40c88e090487fc1abaead831babf1167166e253875004ff2f7fd82e8a6b59', 'meta_adv_1223_raw.json', S),
 ('b33edd321d39ee0d2fa26c13b9492c58f97e634d5e389dbb31f3747ccdeabb77', 'meta_acct_1223_1224_raw.json', S),
 ('90fec83e57c14810a7af1a3726f956479092d17613c07c2d492e227ce9bf18c6', 'meta_hourly_1224_raw.json', S),
 ('92094a3659cdd7d21b600a7364d0dae61a21ca9d920d3fad0bf2f910298fef05', 'meta_adset_hour_1224_raw.json', S),
 ('fbdce0c1b47336ae6ebf9a7aa335862ca8d9ca6943f178c48f66812e9f90cb75', 'budgets_1225_raw.json', S),
 ('f777e7ac98f1b31d5b3828fea0e00e7e727237425cd752d9bfc1315454b7045f', 'meta_camp_7d_1218_1224_raw.json', S),
 ('a4a140454ab746b2b37eebb6b86407f88ec4afb4394f6b32f92a6b803f96c5ea', 'meta_camp_1223_1224_raw.json', S),
 ('jaCBRJKkp5pRYmSJxyYa6SKNnCxUaWTL', 'campaigns_enabled_1225_raw.json', S),
 ('85MFSzczpunx_9ruy7bcxBZVAKR2C5CM', 'meta_history_1224utc_0055_raw.json', S),
 ('01ff81f4f341e3a740c26c0bc1025211d48b9412371cd80bb60d1c7b305a4498', 'ad_ranking_1218_1224_raw.json', S),
 ('"b7":{"count":9,"precision":"EXACT"},"b8":{"count":4,"precision":"EXACT"},"b10":{"count":2,"precision":"EXACT"},"t1224"', 'bands_vip_1224_raw.json', G),
 ('{"data":{"p14"', 'catalog_1224_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
import csv, io
for d in ('1223', '1224'):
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
fn = 'meta_history_1224utc_0055_raw.json'
h = json.load(open(fn, encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
vals = {x.get(k) for x in h['data']['data']['results']['platform_change_list'] for k in ('actor_name', 'user_email')}
assert vals <= {'Meta', 'ユーザー'}, 'names left'
raw = open(fn, encoding='utf-8').read(); assert '\u5897' not in raw
import shutil
_e = json.load(open(TR + 'mcp-Shopify-graphql_query-hmmxkghxqyqg.txt', encoding='utf-8'))['data']
for _k in _e: _e[_k]['tableData']['rows'] = [r for r in _e[_k]['tableData']['rows'] if not any('/checkouts/' in str(x) for x in r.values())]
json.dump({'data': {k: v for k, v in _e.items() if k not in ALIASES}}, open('extras_1224_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-neocdaavffeh.txt', 'adset_profit_1102_1224_raw.json')
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-hjxfvrqnyroq.txt', 'fafp_1223_1224_raw.json')
ex = json.load(open('extras_1224_raw.json', encoding='utf-8'))['data']
for k, v in ex.items(): assert v['parseErrors'] == [], (k, v['parseErrors'])
json.dump({'data': {'utm_day_1224': ex['utm_day_1224']}}, open('utm_day_1224_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('extras', {k: len(v['tableData']['rows']) for k, v in ex.items()})
