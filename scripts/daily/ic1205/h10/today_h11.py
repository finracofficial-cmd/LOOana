# -*- coding: utf-8 -*-
"""12/05 11:53 取り直し（ユーザーが同じ質問をもう一度送った）。0時〜11:53 の途中の数字。日中の数字＝予算の提案はしない。
入力: orders_today_1153_raw（graphql・12/05 00:00 JST 以降の注文・11:53 取得）・meta_camp_hourly_1153_raw（キャンペーン×時間・Meta の取り込み 11:53＝11時台は途中）・meta_history_1205utc_1153_raw
7日（11/28〜12/04）の注文と広告費は today_h10.py と同じ（o1*/orders_by_product_*.txt・w1204.py）"""
import json, csv, io, math, collections, datetime, os, glob, contextlib
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1204.py').read(), g)
A, ALLD, COST = g['A'], g['ALLD'], g['COST']; D7 = ALLD[-7:]; assert D7[0] == '2026-11-28' and D7[-1] == '2026-12-04'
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
      '15596592398578': 'ワイパーリフレッシュツール', '15533186285810': '3WAY着る電気ブランケット', '15606965764338': 'ドアサイド収納ボックス', '8980331987186': 'ナノバブルシャワーヘッド'}   # 8980331987186 は 11:55 に graphql で商品名を確かめた
VIP = {'15412971831538', '15420006727922'}
CAMP = {'スマートノーズEMS美顔器': 'スマートノーズEMS美顔器v2', 'クリアビューレインガードフィルム': 'クリアビューレインガードフィルムv2', '快適マジックインソール': '快適マジックインソール v3'}
cost_of = lambda n: 752 if n == 'ナノガラス脱毛パッド' else COST[n]   # ナノガラス脱毛パッドは色で 757／740（今日の色は取っていない）
od = json.load(open(D0 + 'orders_today_1153_raw.json'))['data']['orders']; assert not od['pageInfo']['hasNextPage']
prod = collections.defaultdict(lambda: dict(o=0, q=0, s=0.0, times=[])); norders = 0; net = 0.0; last = None; n11 = 0
for o in od['nodes']:
    t = datetime.datetime.fromisoformat(o['createdAt'].replace('Z', '+00:00')) + datetime.timedelta(hours=9); assert t.date().isoformat() == '2026-12-05'
    last = t; norders += 1; net += float(o['currentSubtotalPriceSet']['shopMoney']['amount']); seen = set(); n11 += t.hour == 11
    for l in o['lineItems']['nodes']:
        pid = l['product']['id'].split('/')[-1]
        if pid in VIP: continue
        n = ID[pid]; x = prod[n]; x['q'] += l['quantity']; x['s'] += float(l['discountedTotalSet']['shopMoney']['amount'])
        if n not in seen: x['o'] += 1; x['times'].append(t.strftime('%H:%M')); seen.add(n)
ad = collections.defaultdict(lambda: [0.0, 0, 0])
for r in table(D0 + 'meta_camp_hourly_1153_raw.json'):
    x = ad[r['adcampaign_name']]; x[0] += z(r['cost']); x[1] += int(z(r['impressions'])); x[2] += int(z(r['link_clicks']))
adtot = sum(v[0] for v in ad.values())
OB = collections.defaultdict(dict)
for f in sorted(glob.glob('scripts/daily/o1*/orders_by_product_*.txt')):
    for l in open(f):
        if l[0] == '#': continue
        q = l.strip().split(',')
        if len(q) >= 3 and q[0][:5] == '2026-' and q[2].isdigit(): OB[q[1]][q[0]] = int(q[2])
P('■ 12/05 0時〜11:53（途中の数字。注文は Shopify・広告費は Meta の時間別＝11時台は取り込み途中）。日中の数字＝予算の提案はしない')
P(f"  いちばん新しい注文 {last.strftime('%H:%M')}・注文 {norders}件（うち11時台 {n11}件）・売上（値引後）{net:,.0f}・広告費 {adtot:,.0f}・売上÷広告費 {net/adtot:.2f}")
rows = []; gp_all = 0
for camp, v in ad.items():
    n = next((k for k, c in CAMP.items() if c == camp), camp)
    if n == 'カタログ全部（テスト）': continue
    x = prod.get(n, dict(o=0, q=0, s=0.0, times=[])); gp = x['s'] - x['q'] * cost_of(n) if x['q'] else 0.0
    a7 = A(D7, n); o7 = sum(OB[n].get(d, 0) for d in D7); e = v[0] * o7 / a7 if a7 else 0; rows.append((n, x, v, gp, e, o7, a7))
for n, x, v, gp, e, o7, a7 in sorted(rows, key=lambda r: -r[2][0]):
    gp_all += gp; lo, hi = ple(x['o'], e), pge(x['o'], e); p = min(lo, hi); j = '偶然の範囲内' if p >= 0.16 else ('偶然でも起きるが端' if p >= 0.025 else '偶然では起きにくい')
    if n == 'ドアサイド収納ボックス': j = '10:47 に停止'
    P(f"  {n}: 注文 {x['o']}・{x['q']}個・広告費 {v[0]:,.0f}・クリック {v[2]}（クリック1回 {v[0]/max(1,v[2]):.0f}円）・倍率 {gp/v[0]:.2f}｜見込み {e:.1f}件・{'以下' if lo <= hi else '以上'} {p:.0%} → {j}" + (f"｜時刻 {'・'.join(x['times'])}" if x['times'] else ''))
cat = ad['カタログ全部（テスト）']; P(f"  カタログ全部（テスト）: 広告費 {cat[0]:,.0f}・クリック {cat[2]}（商品に分けられない）")
for n, x in prod.items():
    if not any(n == r[0] for r in rows): gp_all += x['s'] - x['q'] * COST.get(n, 0); P(f"  広告なしで売れた: {n} 注文 {x['o']}・{x['q']}個・売上 {x['s']:,.0f}" + ('' if n in COST else '（原価の表に無い→粗利は売上のまま足した）'))
P(f"  店全体: 粗利 {gp_all:,.0f}・広告費 {adtot:,.0f}・倍率 {gp_all/adtot:.2f}・利益 {gp_all-adtot:+,.0f}")
h = json.load(open(D0 + 'meta_history_1205utc_1153_raw.json'))['data']['data']['results']['platform_change_list']
P('■ 変更履歴（UTC 12/05＝日本時間 09:00 以降・11:53 取得）: ' + '／'.join(f"{(int(x_['timestamp'][11:13])+9)%24:02d}:{x_['timestamp'][14:16]} {x_['campaign_name']} {x_['operation']}" for x_ in sorted(h, key=lambda x_: x_['timestamp'])))
open(D0 + 'today_h11.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
