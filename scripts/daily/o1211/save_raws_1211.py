# -*- coding: utf-8 -*-
"""12/12 00時台の取得結果を会話の記録からそのまま保存する。
Shopify は 12/06 から graphql の shopifyqlQuery（1回の呼び出しに別名つきで数本）で取っている。結果には問い合わせの文が入らないので、
送った文は会話の記録の「呼び出し」の側から取り出し、これまでと同じ形（query・columns・rows〔文字列の並び・null は ''〕）に直して保存する。数字は手で写さない。"""
import json, glob, os, re, subprocess, sys
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
ALIASES = ['sales_1211', 'store_1211', 'var_1211', 'sess_1211', 'sess_source_1211', 'hourly_sales_1211', 'hourly_sess_1211',
           'orders_by_product_1210_1211', 'orders_7d_1205_1211', 'multi_orders_1211', 'lp_1211', 'lp_1204_1210',
           'utm_camp_1211', 'utm_camp_1205_1211', 'utm_cat_prod_1211', 'utm_cat_prod_1205_1211', 'utm_content_nano_1211', 'utm_content_1211']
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
    json.dump({'query': qry[a], 'columns': cols, 'rows': rows, 'rowCount': len(rows), 'source': 'graphql shopifyqlQuery（12/12 00時台）'}, open(a + '_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a + '_raw.json', 'ok', len(rows), '|', qry[a][:90])
S = '{"success"'; G = '{"data"'
PAIRS = [
 ('aeccc2570b96b2d0ea6480323cca5cd12be57240cdb8b44c8504f31aadf099bb', 'meta_adv_1210_raw.json', S),
 ('24bf1ff7d1b23ce11188cb2d45f1e33c03152f410035d49788b2b7d71ac234ef', 'meta_adv_1211_raw.json', S),
 ('b607613aab4ca996b2ee6daea8f67e496430289dd50a2bb3e8b814c6f29ae581', 'meta_hourly_1211_raw.json', S),
 ('db61cb34adc951368c99d82043ed0bd8ed1f885c23402eafd136fb67b7a3de08', 'budgets_1212_raw.json', S),
 ('9186f3a9d156d85cafc7119fe697ad399830c4d574c5e0a9a6bee4504e8cc129', 'meta_camp_7d_1205_1211_raw.json', S),
 ('u5YcnGq7hFMWzReuwa4vitDSfwuPFcbT', 'campaigns_enabled_1212_raw.json', S),
 ('eTzsaVGqVva_QTL25pCJMuYXBkNvcvm7', 'meta_history_1211utc_0015_raw.json', S),
 ('"b7":{"count":10,"precision":"EXACT"},"b8":{"count":2', 'bands_vip_1211_raw.json', G),
 ('{"data":{"utm_day_1211":{"parseErrors"', 'extras_1211_raw.json', G),
]
for k, f, p in PAIRS:
    r = subprocess.run([sys.executable, 'extract.py', k, f, p], capture_output=True, text=True)
    if r.returncode: bad += 1; print('FAIL', f, r.stderr[-200:])
    else: print(r.stdout.strip())
assert not bad

# 広告ごとの取得は 12/12 から ad_id・action_video_view つき（meta_adv_*）。Supermetrics が ad_id を 5列目に並べ替えて返すので、
# これまでのスクリプト（prep・deep は列の位置で読む）用に、もとの10列（date〜purchase）だけの meta_ad_* を機械的に作る。数字は写していない
import csv, io
for d in ('1210', '1211'):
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
h = json.load(open('meta_history_1211utc_0015_raw.json', encoding='utf-8'))
for x in h['data']['data']['results']['platform_change_list']:
    for k in ('actor_name', 'user_email'):
        if x.get(k) not in (None, '', 'Meta'): x[k] = 'ユーザー'
json.dump(h, open('meta_history_1211utc_0015_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
# 追加の取得（1回の graphql に別名で入れたもの）を、使い道ごとのファイルに分ける
ex = json.load(open('extras_1211_raw.json', encoding='utf-8'))['data']
for k, v in ex.items(): assert v['parseErrors'] == [], (k, v['parseErrors'])
json.dump({'data': {'utm_day_1211': ex['utm_day_1211']}}, open('utm_day_1211_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
# 夜の確認（結果が大きく、道具がファイルに保存したもの）
import shutil
shutil.copy('/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-1797001800469-37weac.txt', 'night_hourly_0010_raw.json')
n = json.load(open('night_hourly_0010_raw.json', encoding='utf-8'))['data']; print('night', list(n.keys()), len(n['s']['tableData']['rows']), len(n['h']['tableData']['rows']), len(n['od']['nodes']))
