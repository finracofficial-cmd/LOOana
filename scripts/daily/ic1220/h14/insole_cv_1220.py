# 12/20 15時台 ユーザー「インソールとクリアビューどうしたって感じだぞ」
# 快適マジックインソール v4-2（広告B・C）・クリアビューレインガードフィルム v2（古い広告セット→コピー）の日ごとの数字
# 入力: data/daily/daily_ad_video.csv・daily_utm_content.csv（12/19 まで）・meta_ads_today_1220_raw.json・shop_h14_1220_raw.json（今日の印つき・15時台の途中まで）
import json, csv, collections
R = '/home/user/LOOana/'
def num(x):
    try: return float(x)
    except: return 0.0
def meta(f):
    L = json.load(open(f))['data']['data'].splitlines()
    hdr = L[0][L[0].index('{') + 1:L[0].index('}')].split(',')
    return [dict(zip(hdr, next(csv.reader([l.strip()])))) for l in L[1:]]
COST = {'快適マジックインソール': 677, 'クリアビューレインガードフィルム': 640}
src = open(R + 'scripts/product_tabs.py', encoding='utf-8').read()
for k in COST:
    i = src.find("'" + k + "':")
    if i >= 0: COST[k] = int(src[i + len(k) + 3:].split(',')[0].split('}')[0])
ad = collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['date'] >= '2026-12-12' and ('インソール' in r['campaign'] or 'クリアビュー' in r['campaign']):
        k = (r['date'], r['adset'], r['ad'], r['ad_id']); ad[k]['cost'] += num(r['cost']); ad[k]['clk'] += num(r['link_clicks']); ad[k]['v3'] += num(r['video_3s']); ad[k]['imp'] += num(r['imp'])
for r in meta('meta_ads_today_1220_raw.json'):
    if 'インソール' in r['adcampaign_name'] or 'クリアビュー' in r['adcampaign_name']:
        k = ('2026-12-20', r['adset_name'], r['ad_name'], r['ad_id']); ad[k]['cost'] += num(r['cost']); ad[k]['clk'] += num(r['link_clicks']); ad[k]['v3'] += num(r['action_video_view']); ad[k]['imp'] += num(r['impressions'])
ut = collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open(R + 'data/daily/daily_utm_content.csv', encoding='utf-8')):
    if r['date'] >= '2026-12-12': ut[(r['date'], r['utm_content'])]['o'] += int(r['orders']); ut[(r['date'], r['utm_content'])]['s'] += int(r['gross']) - int(r['disc']); ut[(r['date'], r['utm_content'])]['u'] += int(r['items'])
for r in json.load(open('shop_h14_1220_raw.json'))['data']['utm']['tableData']['rows']:
    k = ('2026-12-20', r['order_utm_content']); ut[k]['o'] += int(r['orders']); ut[k]['s'] += int(r['gross_sales']) + int(r['discounts']); ut[k]['u'] += int(r['net_items_sold'])
out = []
for prod, key in (('快適マジックインソール', 'インソール'), ('クリアビューレインガードフィルム', 'クリアビュー')):
    out.append(f'■ {prod}（原価 {COST[prod]}円・印つきの注文は utm_content＝広告ID・VIP特典の行を含む個数）')
    out.append('  日｜広告セット・広告｜広告費｜クリック｜1人呼ぶ値段｜クリック率｜見た人が押す（3秒見た人のうち）｜印つきの注文・個数・実売｜粗利÷広告費')
    tot = collections.Counter()
    for k in sorted(k for k in ad if key in k[1]):
        a = ad[k]; u = ut[(k[0], k[3])]
        if a['cost'] <= 0 and not u['o']: continue
        gp = u['s'] - COST[prod] * u['u']
        out.append(f"  {k[0][5:]}｜{k[1].replace(prod,'').strip() or '（本体）'} {k[2]}｜{a['cost']:,.0f}｜{a['clk']:.0f}｜{(a['cost']/a['clk']) if a['clk'] else 0:.0f}円｜{a['clk']/a['imp'] if a['imp'] else 0:.2%}｜{a['clk']/a['v3'] if a['v3'] else 0:.1%}｜{u['o']}・{u['u']}・{u['s']:,}｜{gp/a['cost'] if a['cost'] else 0:.2f}")
        if k[0] >= '2026-12-13': 
            tot[k[1]+'|cost'] += a['cost']; tot[k[1]+'|clk'] += a['clk']; tot[k[1]+'|o'] += u['o']; tot[k[1]+'|gp'] += gp; tot[k[1]+'|v3'] += a['v3']
    for s in sorted({x.split('|')[0] for x in tot}):
        c = tot[s+'|cost']; k_ = tot[s+'|clk']
        out.append(f"  通算（12/13〜今日の途中）{s}: 広告費 {c:,.0f}・{k_:.0f}クリック・1人 {c/k_ if k_ else 0:.0f}円・見た人が押す {k_/tot[s+'|v3'] if tot[s+'|v3'] else 0:.1%}・印つき {tot[s+'|o']}注文・粗利÷広告費 {tot[s+'|gp']/c if c else 0:.2f}")
    out.append('')
open('insole_cv_1220.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out)); print(COST)
