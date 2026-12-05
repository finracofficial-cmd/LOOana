# -*- coding: utf-8 -*-
"""12/05 11時台 ユーザー「マルチクリップ本日は結構売れてるけどどう？／ドアサイドは停止した」
0〜10時台（〜10:59）で切る。日中の数字なので予算の提案はしない。
入力（結果をそのまま保存）: orders_today_1108_raw（graphql・12/05 00:00 JST 以降の注文・11:08 取得）・meta_camp_hourly_1205_raw（キャンペーン×時間・fresh・11:08）・
  meta_camp_today_1109_raw（キャンペーン別の Meta 計上・11:09）・meta_history_*（変更履歴）／過去の同じ時刻: ../../ic1203/h10/sales_h10_raw（11/12〜12/03）・../../o1204/hourly_sales_1204_raw・
  ../../ic1202/h14/meta_hourly_1111_1202_raw・../../o1203/meta_hourly_1203_raw・../../o1204/meta_hourly_1204_raw／7日（11/28〜12/04）の注文と広告費: o1*/orders_by_product_*.txt・w1204.py"""
import json, csv, io, re, math, collections, datetime, os, glob, contextlib, statistics as st
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1204.py').read(), g)
A, ALLD, COST, MAP = g['A'], g['ALLD'], g['COST'], g['MAP']; D7 = ALLD[-7:]; assert D7[0] == '2026-11-28' and D7[-1] == '2026-12-04'
out = []
def P(s=''): print(s); out.append(s)
z = lambda x: 0.0 if x in ('null', '', None) else float(x)
def table(f):
    raw = json.load(open(f, encoding='utf-8'))['data']['data']; head, *lines = raw.split('\n'); cols = head[head.index('{') + 1:head.index('}')].split(',')
    return [dict(zip(cols, r)) for r in csv.reader(io.StringIO('\n'.join(l.strip() for l in lines))) if r]
pge = lambda k, e: 1 - sum(math.exp(-e + i * math.log(e) - math.lgamma(i + 1)) for i in range(k)) if e > 0 else 1.0
ple = lambda k, e: sum(math.exp(-e + i * math.log(e) - math.lgamma(i + 1)) for i in range(k + 1)) if e > 0 else 1.0
ID = {'9241857327346': '伸縮ガラスクリーナー', '9056544817394': 'ナノガラス脱毛パッド', '15575379575026': '2WAY防眩サンバイザー', '9143404429554': 'スマートノーズEMS美顔器', '9184429736178': 'W固定スマホ車載ホルダー', '9234923127026': '4-in-1マルチクリーナー',
      '15492836196594': 'ワイド水切りワイパー', '15507364118770': 'クリアビューレインガードフィルム', '9200652419314': '快適マジックインソール', '15541716844786': '360°マルチクリップ車載スマホホルダー', '15581127475442': 'ナノガラス爪やすり',
      '15596592398578': 'ワイパーリフレッシュツール', '15533186285810': '3WAY着る電気ブランケット', '15606965764338': 'ドアサイド収納ボックス'}   # ic1202/igshop/products_active_1935_raw.json と ic1204/doorbox で確かめた ID
VIP = {'15412971831538', '15420006727922'}
CAMP = {'スマートノーズEMS美顔器': 'スマートノーズEMS美顔器v2', 'クリアビューレインガードフィルム': 'クリアビューレインガードフィルムv2', '快適マジックインソール': '快適マジックインソール v3'}
VARC_NANO = 752   # ナノガラス脱毛パッドは色で 757／740。今日の分は色が取れていないので中間の 752 で置く（差は1個 ±12円）
H = 10
# ---- 今日の注文（0〜10時台）----
od = json.load(open(D0 + 'orders_today_1108_raw.json'))['data']['orders']; assert not od['pageInfo']['hasNextPage']
prod = collections.defaultdict(lambda: dict(o=0, q=0, s=0.0, times=[])); norders = 0; net = 0.0; last = None
for o in od['nodes']:
    t = datetime.datetime.fromisoformat(o['createdAt'].replace('Z', '+00:00')) + datetime.timedelta(hours=9); assert t.date().isoformat() == '2026-12-05'
    last = t
    if t.hour > H: continue
    norders += 1; net += float(o['currentSubtotalPriceSet']['shopMoney']['amount']); seen = set()
    for l in o['lineItems']['nodes']:
        pid = l['product']['id'].split('/')[-1]
        if pid in VIP: continue
        n = ID[pid]; x = prod[n]; x['q'] += l['quantity']; x['s'] += float(l['discountedTotalSet']['shopMoney']['amount'])
        if n not in seen: x['o'] += 1; x['times'].append(t.strftime('%H:%M')); seen.add(n)
# ---- 今日の広告（0〜10時台）----
ad = collections.defaultdict(lambda: [0.0, 0, 0])
for r in table(D0 + 'meta_camp_hourly_1205_raw.json'):
    if int(r['hourly_stats_aggregated_by_advertiser_time_zone'][:2]) <= H:
        x = ad[r['adcampaign_name']]; x[0] += z(r['cost']); x[1] += int(z(r['impressions'])); x[2] += int(z(r['link_clicks']))
adtot = sum(v[0] for v in ad.values())
# ---- 7日の注文（商品別）----
OB = collections.defaultdict(dict)
for f in sorted(glob.glob('scripts/daily/o1*/orders_by_product_*.txt')):
    for l in open(f):
        if l[0] == '#': continue
        q = l.strip().split(',')
        if len(q) >= 3 and q[0][:5] == '2026-' and q[2].isdigit(): OB[q[1]][q[0]] = int(q[2])
cost_of = lambda n: VARC_NANO if n == 'ナノガラス脱毛パッド' else COST[n]
P('■ 12/05 0〜10時台（〜10:59）の商品別（注文は Shopify・11:08 取得／広告費は Meta・時間別）。日中の数字＝予算の提案はしない')
P(f"  いちばん新しい注文 {last.strftime('%H:%M')}・注文 {norders}件・売上（値引後）{net:,.0f}・広告費 {adtot:,.0f}・売上÷広告費 {net/adtot:.2f}")
rows = []
for camp, v in ad.items():
    n = next((k for k, c in CAMP.items() if c == camp), camp)
    if n == 'カタログ全部（テスト）': continue
    x = prod.get(n, dict(o=0, q=0, s=0.0, times=[])); gp = x['s'] - x['q'] * cost_of(n) if x['q'] else 0.0
    a7 = A(D7, n); o7 = sum(OB[n].get(d, 0) for d in D7); e = v[0] * o7 / a7 if a7 else 0
    rows.append((n, x, v, gp, e, o7, a7))
gp_all = 0
for n, x, v, gp, e, o7, a7 in sorted(rows, key=lambda r: -r[2][0]):
    gp_all += gp
    lo, hi = ple(x['o'], e), pge(x['o'], e); p = min(lo, hi); j = '偶然の範囲内' if p >= 0.16 else ('偶然でも起きるが端' if p >= 0.025 else '偶然では起きにくい')
    P(f"  {n}: 注文 {x['o']}・{x['q']}個・広告費 {v[0]:,.0f}・クリック {v[2]}（クリック率 {v[2]/v[1]:.2%}・クリック1回 {v[0]/max(1,v[2]):.0f}円）・倍率 {gp/v[0]:.2f}｜見込み {e:.1f}件（7日 {o7}注文÷{a7:,.0f}円）・{'以下' if lo <= hi else '以上'} {p:.0%} → {j}" + (f"｜時刻 {'・'.join(x['times'])}" if x['times'] else ''))
cat = ad['カタログ全部（テスト）']; P(f"  カタログ全部（テスト）: 広告費 {cat[0]:,.0f}・クリック {cat[2]}（商品に分けられない）")
noad = [(n, x) for n, x in prod.items() if not any(n == r[0] for r in rows)]
for n, x in noad: gp_all += x['s'] - x['q'] * COST[n]; P(f"  広告なしで売れた: {n} 注文 {x['o']}・{x['q']}個・売上 {x['s']:,.0f}")
P(f"  店全体（0〜10時台）: 粗利 {gp_all:,.0f}・広告費 {adtot:,.0f}・倍率 {gp_all/adtot:.2f}・利益 {gp_all-adtot:+,.0f}")
# ---- 同じ時刻の過去21日（売上÷広告費・注文）----
SO = collections.defaultdict(lambda: [0, 0.0])
for d, h, o, gr, dis in json.load(open('scripts/daily/ic1203/h10/sales_h10_raw.json'))['rows']: SO[d[:10]][0] += int(o); SO[d[:10]][1] += float(gr) + float(dis)
for h, o, gr, dis in json.load(open('scripts/daily/o1204/hourly_sales_1204_raw.json'))['rows']:
    if int(h) <= H: SO['2026-12-04'][0] += int(o); SO['2026-12-04'][1] += float(gr) + float(dis)
MC = collections.defaultdict(float)
for r in table('scripts/daily/ic1202/h14/meta_hourly_1111_1202_raw.json'):
    if int(r['hourly_stats_aggregated_by_advertiser_time_zone'][:2]) <= H: MC[r['date']] += z(r['cost'])
for d_, f in (('2026-12-03', 'scripts/daily/o1203/meta_hourly_1203_raw.json'), ('2026-12-04', 'scripts/daily/o1204/meta_hourly_1204_raw.json')):
    MC[d_] = sum(z(r['cost']) for r in table(f) if int(r['hourly_stats_aggregated_by_advertiser_time_zone'][:2]) <= H)
days = sorted(d for d in SO if d in MC and d < '2026-12-05')[-21:]; assert len(days) == 21 and days[-1] == '2026-12-04', days
roas = sorted(SO[d][1] / MC[d] for d in days); ords = sorted(SO[d][0] for d in days); spends = sorted(MC[d] for d in days)
r0 = net / adtot
P(f"■ 同じ時刻（0〜10時台）の過去21日（{days[0][5:]}〜{days[-1][5:]}）と: 売上÷広告費 {r0:.2f}（21日 {roas[0]:.2f}〜{roas[-1]:.2f}・中央値 {st.median(roas):.2f}・今日より低い日 {sum(1 for x in roas if x < r0)}/21）・注文 {norders}（{ords[0]}〜{ords[-1]}・中央値 {st.median(ords):.0f}）・広告費 {adtot:,.0f}（{spends[0]:,.0f}〜{spends[-1]:,.0f}・中央値 {st.median(spends):,.0f}）")
# ---- 360°マルチクリップ車載スマホホルダー: 直近の日ごと ----
n = '360°マルチクリップ車載スマホホルダー'; WIN = g['WIN']; agg = g['agg']
P('■ 360°マルチクリップ車載スマホホルダーの日ごと（終日・注文｜広告費｜倍率）')
line = []
for d in ALLD[-7:]:
    WIN['m' + d] = [d]; N, DC, Q, K = agg([d], 'm' + d); a = A([d], n); line.append(f"{d[5:]} {OB[n].get(d,0)}注文｜{a:,.0f}｜{(N.get(n,0)-K.get(n,0))/a:.2f}")
P('  ' + '・'.join(line)); x = prod[n]; v = ad[n]
P(f"  今日 0〜10時台: {x['o']}注文（{'・'.join(x['times'])}）・{x['q']}個・広告費 {v[0]:,.0f}・クリック {v[2]}（クリック率 {v[2]/v[1]:.2%}｜直近3日 1.99%・クリック1回 {v[0]/v[2]:.0f}円｜直近3日 131円）・倍率 {(x['s']-x['q']*COST[n])/v[0]:.2f}")
mt = {r['adcampaign_name']: r for r in table(D0 + 'meta_camp_today_1109_raw.json')}[n]
P(f"  Meta の計上（11:09・今日のここまで）: 広告費 {z(mt['cost']):,.0f}・クリック {int(z(mt['link_clicks']))}・LPV {int(z(mt['landing_page_views']))}・カート {int(z(mt['offsite_conversions_fb_pixel_add_to_cart']))}・購入 {int(z(mt['offsite_conversions_fb_pixel_purchase']))}")
# ---- ドアサイド収納ボックス: 停止まで ----
h = json.load(open(D0 + 'meta_history_1205utc_1108_raw.json'))['data']['data']['results']['platform_change_list']
stop = [x_ for x_ in h if x_['operation'] == 'UPDATE_CAMPAIGN_RUN_STATUS' and x_['campaign_name'] == 'ドアサイド収納ボックス']; assert len(stop) == 1 and len(h) == 1   # UTC 12/05 の変更はこの1件だけ
t = stop[0]['timestamp']; jst = f"{(int(t[11:13]) + 9) % 24:02d}:{t[14:16]}"
h4 = json.load(open(D0 + 'meta_history_1204utc_1112_raw.json'))['data']['data']['results']['platform_change_list']; assert max(x_['timestamp'] for x_ in h4) == '2026-12-04T17:42:50+0000'   # 02:42 のあと 09:00 までの変更は無い
d4 = [r for r in table('scripts/daily/o1204/meta_ad_1204_raw.json') if r['adcampaign_name'] == 'ドアサイド収納ボックス'][0]; d5 = {r['adcampaign_name']: r for r in table(D0 + 'meta_camp_today_1109_raw.json')}['ドアサイド収納ボックス']
c = z(d4['cost']) + z(d5['cost']); i = z(d4['impressions']) + z(d5['impressions']); k = z(d4['link_clicks']) + z(d5['link_clicks']); lp = z(d4['landing_page_views']) + z(d5['landing_page_views']); atc = z(d4['offsite_conversions_fb_pixel_add_to_cart']) + z(d5['offsite_conversions_fb_pixel_add_to_cart'])
o = prod.get('ドアサイド収納ボックス', dict(o=0))['o']; gpu = 3980 - 1083
P(f"■ ドアサイド収納ボックス: {jst} にキャンペーンを停止（変更履歴）。出してから（12/04 17:32〜12/05 {jst}）広告費 {c:,.0f}（12/04 は暫定）・表示 {i:,.0f}・クリック {k:.0f}（クリック率 {k/i:.2%}・クリック1回 {c/k:.0f}円）・LPV {lp:.0f}・カート（Meta）{atc:.0f}・注文 {o}")
P(f"  事故停止の線 8,691円には届いていない（{c/8691:.0%}）。倍率 1.25 に要る買われ方（広告費 {gpu/1.25:,.0f}円に1個）なら見込み {c/(gpu/1.25):.1f}個 → 0個は {math.exp(-c/(gpu/1.25)):.0%}。クリック1回 {c/k:.0f}円で 1.25 にするには {gpu/1.25/(c/k):.0f}クリックに1個（{(c/k)*1.25/gpu:.1%}）")
open(D0 + 'today_h10.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
