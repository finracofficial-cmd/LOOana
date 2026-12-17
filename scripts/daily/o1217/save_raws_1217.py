# -*- coding: utf-8 -*-
"""12/18 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1217', 'store_1217', 'var_1217', 'sess_1217', 'sess_source_1217', 'hourly_sales_1217', 'hourly_sess_1217',
           'orders_by_product_1216_1217', 'orders_7d_1211_1217', 'multi_orders_1217', 'lp_1217', 'lp_1210_1216',
           'utm_camp_1217', 'utm_camp_1211_1217', 'utm_cat_prod_1217', 'utm_cat_prod_1211_1217', 'utm_content_nano_1217', 'utm_content_1217']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/18 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('58c61cb70b4d8d4b7fec2e32394ab1c2b401cc6a15c16210bcacda395f04227b', 'meta_adv_1217_raw.json', S),
 ('286fd70c2dcc22b584a886a6b2b4f8fcdab9c4a9962c2b5da36cdc91dc0b1feb', 'meta_adv_1216_raw.json', S),
 ('2b3b92420bf46cf9bd728cc9de5c9cadd23fd786c0c8b4c1ca0e5dddb7acbd06', 'meta_acct_1216_1217_raw.json', S),
 ('7bc3be29d2516c65475dbf038d2d487f055a7b3bb6760afe0cd891479afe621f', 'meta_hourly_1217_raw.json', S),
 ('5ab7baf9c7e68112d7c871c77051525b1627cf26bf71cab3e8252bc8c7046f84', 'budgets_1218_raw.json', S),
 ('335e5e789619348c8c335ad6a46ddaf1b20d2a72ffee00807415229b93a72e37', 'meta_camp_7d_1211_1217_raw.json', S),
 ('7e0af0bbe1fd9ffe9470dd44f1835dc3fd55f1bae805ee7a41592cd3f53b9198', 'meta_camp_1216_1217_raw.json', S),
 ('MWCt7dG_569wu2x8vQ__YCf96SzWF7ry', 'campaigns_enabled_1218_raw.json', S),
 ('ARnbPke2LkRmRbv5cCDjacqgLe5FMzLm', 'meta_history_1217utc_0010_raw.json', S),
 ('"b7":{"count":9,"precision":"EXACT"},"b8":{"count":1', 'bands_vip_1217_raw.json', G),
 ('{"data":{"utm_day_1217":{"parseErrors"', 'extras_1217_raw.json', G),
]
bad = 0
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad
import csv, io
for d in ('1216', '1217'):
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
fn = 'meta_history_1217utc_0010_raw.json'
h = json.load(open(fn, encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
vals = {x.get(k) for x in h['data']['data']['results']['platform_change_list'] for k in ('actor_name', 'user_email')}
assert vals <= {'Meta', 'ユーザー'}, 'names left'
raw = open(fn, encoding='utf-8').read(); assert '\u5897' not in raw
ex = json.load(open('extras_1217_raw.json', encoding='utf-8'))['data']
for k, v in ex.items(): assert v['parseErrors'] == [], (k, v['parseErrors'])
json.dump({'data': {'utm_day_1217': ex['utm_day_1217']}}, open('utm_day_1217_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
import shutil
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-1797519819850-ddocgr.txt', 'night_hourly_0010_raw.json')
n = json.load(open('night_hourly_0010_raw.json', encoding='utf-8'))['data']; print('night', list(n.keys()), len(n['s']['tableData']['rows']), len(n['h']['tableData']['rows']), len(n['od']['nodes']))
for k in ('t1216','c1216','t1217','c1217','d1217'): print(k, n[k])
print('history names ok', len(h['data']['data']['results']['platform_change_list']))

shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-1797519819883-7foqal.txt', 'adset_profit_1102_1217_raw.json')
a = json.load(open('adset_profit_1102_1217_raw.json', encoding='utf-8'))['data']
for k, v in a.items(): assert v['parseErrors'] == [] and len(v['tableData']['rows']) < 1000, (k, len(v['tableData']['rows'])); print('adset', k, len(v['tableData']['rows']))
