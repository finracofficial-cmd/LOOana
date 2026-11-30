# -*- coding: utf-8 -*-
"""12/01 08時台 ユーザー「11月の売上、総合原価、利益、最終利益は」
11/1〜11/30 の店全体。売上・原価は w1130.py（data/daily の CSV・11/1〜30）の結果（/tmp/rep1130w.pkl を先に作り直す:
  cd /home/user/LOOana && python3 scripts/daily/w1130.py）。広告費は data/daily/daily_ad.csv の 11月の合計のうち、
  11/30（12/01 00時台の暫定 178,380）を 12/01 08:24 の取り直し（meta_camp_1130_0824_raw.json）で置き換える。
決済手数料は「毎月1日に直近100注文で測り直す」決まり（SKILL）どおり、11/30 までの直近100注文の決済方法×金額で率を出す。
返品は利益から引かない（A案）。別に並べる。Shopify の月額・アプリ代などはここに入っていない。"""
import json, pickle, csv, collections
W = '/home/user/LOOana/scripts/daily/ic1201/nov/'
R = pickle.load(open('/tmp/rep1130w.pkl', 'rb'))
assert R['CUM'][0] == '2026-11-01' and R['CUM'][-1] == '2026-11-30' and len(R['CUM']) == 30
days = R['CUM']
sales = sum(R['STORE'][d] for d in days)
assert abs(sum(R['NC'].values()) - sales) < 1
cogs = sum(R['KC'].values())
qty = sum(R['QC'].values())
# Shopify を直接（店全体・11月）
st = json.load(open(W + 'store_nov_raw.json'))
assert st['query'].endswith('SINCE 2026-11-01 UNTIL 2026-11-30')
o, g, dis, ret, net, nis = [float(x) for x in st['rows'][0]]
assert abs((g + dis) - sales) < 1, (g + dis, sales)
# 広告費: CSV の 11月 − 11/30 の暫定 ＋ 11/30 の取り直し
ad_csv = collections.defaultdict(float)
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad.csv', encoding='utf-8')):
    if r['date'][:7] == '2026-11': ad_csv[r['date']] += float(r['cost'])
assert len(ad_csv) == 30 and abs(sum(ad_csv.values()) - R['ACCTC']) < 1
assert abs(ad_csv['2026-11-30'] - 178380) < 1
m = json.load(open(W + 'meta_camp_1130_0824_raw.json'))['data']
assert m['cache_used'] is False
lines = m['data'].split('\n')[1:]
ad1130 = sum(float(l.strip().split(',')[2]) for l in lines if l.strip())
ad = sum(ad_csv.values()) - ad_csv['2026-11-30'] + ad1130
cat = R['CATC'] - 8765 + [float(l.strip().split(',')[2]) for l in lines if 'カタログ全部（テスト）' in l][0]   # 11/30 のカタログも取り直しに置き換える（暫定 8,765）
assert abs(R['CAT1'] - 8765) < 1
# 決済手数料の率（直近100注文・金額で重みづけ）
RATE = {'shopify_payments': 0.0325, 'KOMOJU - スマホ決済 (Smartphone Payments)': 0.041, 'KOMOJU - Paidy': 0.041}
od = json.load(open(W + 'orders_last100_raw.json'))['data']['orders']['nodes']
assert len(od) == 100
amt = collections.Counter(); cnt = collections.Counter()
for x in od:
    gws = x['paymentGatewayNames']; assert len(gws) == 1 and gws[0] in RATE, gws
    amt[gws[0]] += float(x['totalPriceSet']['shopMoney']['amount']); cnt[gws[0]] += 1
tot = sum(amt.values()); rate = sum(amt[k] * RATE[k] for k in amt) / tot
fee = sales * rate
gp = sales - cogs; profit = gp - ad; final = profit - fee
out = []
def P(s=''): print(s); out.append(s)
P('■ 2026年11月（11/1〜11/30・30日）店全体')
P(f'  注文 {o:,.0f}件・個数 {qty:,}個（返品を引く前）')
P(f'  売上（値引後・返品を引く前）{sales:,.0f}円 ＝ 総売上 {g:,.0f} − 値引 {-dis:,.0f}')
P(f'  原価（送料込み・CJ）{cogs:,.0f}円（売上の {cogs/sales:.1%}）')
P(f'  粗利（売上 − 原価）{gp:,.0f}円（{gp/sales:.1%}）')
P(f'  広告費（Meta）{ad:,.0f}円（売上の {ad/sales:.1%}・うちカタログ {cat:,.0f}）｜11/30 は 12/01 08:24 の取り直し {ad1130:,.0f}（00時台の暫定 {ad_csv["2026-11-30"]:,.0f}）')
P(f'  利益（売上 − 原価 − 広告費）{profit:,.0f}円（利益率 {profit/sales:.1%}・倍率 {(sales-cogs)/ad:.2f}・売上÷広告費 {sales/ad:.2f}）・1日あたり {profit/30:,.0f}円')
P(f'  決済手数料 {fee:,.0f}円（売上 × {rate:.3%}。率は 11/30 までの直近100注文〔{od[-1]["name"]}〜{od[0]["name"]}〕の金額の割合: ' + '・'.join(f"{k.replace('KOMOJU - ', '').replace(' (Smartphone Payments)', '')} {amt[k]/tot:.1%}（{cnt[k]}件・{RATE[k]:.2%}）" for k in sorted(amt, key=lambda k: -amt[k])) + '）')
P(f'  最終利益（利益 − 決済手数料）{final:,.0f}円（{final/sales:.1%}）・1日あたり {final/30:,.0f}円')
P(f'  （別に）返品 {-ret:,.0f}円。返品も引くと {final+ret:,.0f}円。Shopify の月額・アプリ代・そのほかの経費は入っていない')
P(f'  照合: 売上 ＝ Shopify を直接（総売上 − 値引）{g+dis:,.0f}・商品別の合計 {sum(R["NC"].values()):,.0f}／Shopify の net_sales（返品も引いた額）{net:,.0f}')
json.dump(dict(sales=sales, cogs=cogs, ad=ad, ad1130=ad1130, profit=profit, rate=rate, fee=fee, final=final, ret=-ret, orders=o, qty=qty), open(W + 'nov_1201.json', 'w'), ensure_ascii=False)
open(W + 'nov_1201.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
