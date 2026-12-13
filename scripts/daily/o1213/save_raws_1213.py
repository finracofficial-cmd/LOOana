# -*- coding: utf-8 -*-
"""12/14 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1213', 'store_1213', 'var_1213', 'sess_1213', 'sess_source_1213', 'hourly_sales_1213', 'hourly_sess_1213',
           'orders_by_product_1212_1213', 'orders_7d_1207_1213', 'multi_orders_1213', 'lp_1213', 'lp_1206_1212',
           'utm_camp_1213', 'utm_camp_1207_1213', 'utm_cat_prod_1213', 'utm_cat_prod_1207_1213', 'utm_content_nano_1213', 'utm_content_1213']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/14 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('97f15c25831ae9e245ac137588c40dcee46cf63f748f5e34a7310434ff9be4a1', 'meta_adv_1212_raw.json', S),
 ('6079177a7f64ea35e3e43c6af00cee98145b5455f7c90b7625684c31beaf00c6', 'meta_adv_1213_raw.json', S),
 ('470abfed7d8161eb4f8d936724b19cba622f10ac3d1a6d21b0a9d18941b77bb8', 'meta_hourly_1213_raw.json', S),
 ('2b0eedd9d78e24241a0699f4ed43475e44d629dc7ac92f64790a40e10a0e1687', 'budgets_1214_raw.json', S),
 ('804f7fff560b52163fdc355a5cf0d5415d8817578c6d7261a73b242b76bc4de9', 'meta_camp_7d_1207_1213_raw.json', S),
 ('zgbxCU78z3gCSR7SRTLKuTGV6VkT9p5G', 'campaigns_enabled_1214_raw.json', S),
 ('"b7":{"count":10,"precision":"EXACT"},"b8":{"count":4', 'bands_vip_1213_raw.json', G),
 ('{"data":{"utm_day_1213":{"parseErrors"', 'extras_1213_raw.json', G),
 ('{"data":{"c1213":{"count":5}', 'night_pay_1213_raw.json', G),
]
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad

# 広告ごとの取得は 12/12 から ad_id・action_video_view つき（meta_adv_*）。Supermetrics が ad_id を 5列目に並べ替えて返すので、
# これまでのスクリプト（prep・deep は列の位置で読む）用に、もとの10列（date〜purchase）だけの meta_ad_* を機械的に作る。数字は写していない
import csv, io
for d in ('1212', '1213'):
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
import shutil
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/toolu_01Sb5HzBNF8ahEs1jJoLv3E1.txt', 'meta_history_1213utc_0005_raw.json')
h = json.load(open('meta_history_1213utc_0005_raw.json', encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open('meta_history_1213utc_0005_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
# 追加の取得（1回の graphql に別名で入れたもの）を、使い道ごとのファイルに分ける
ex = json.load(open('extras_1213_raw.json', encoding='utf-8'))['data']
for k, v in ex.items(): assert v['parseErrors'] == [], (k, v['parseErrors'])
json.dump({'data': {'utm_day_1213': ex['utm_day_1213']}}, open('utm_day_1213_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
# 夜の確認（結果が大きく、道具がファイルに保存したもの）
import shutil
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-1797174272445-kbaawg.txt', 'night_hourly_0005_raw.json')
n = json.load(open('night_hourly_0005_raw.json', encoding='utf-8'))['data']; print('night', list(n.keys()), len(n['s']['tableData']['rows']), len(n['h']['tableData']['rows']), len(n['od']['nodes']))

h = json.load(open('meta_history_1213utc_0005_raw.json', encoding='utf-8'))
vals = {x.get(k) for x in h['data']['data']['results']['platform_change_list'] for k in ('actor_name', 'user_email')}
assert vals <= {'Meta', 'ユーザー'}, 'names left'
print('history names ok', len(h['data']['data']['results']['platform_change_list']))
