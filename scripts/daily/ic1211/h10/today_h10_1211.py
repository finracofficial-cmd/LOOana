# -*- coding: utf-8 -*-
"""12/11 11:3x ユーザー「今のパフォのわるさはなに？」。日中の数字＝予算の提案はしない。
入力（09:14 の取得）: shop_hourly_1120_1211_h10_raw（h 売上の時間別・v 来訪の時間別・p 今日の商品別）・meta_hourly_1120_1211_h10_raw（アカウントの時間別）・meta_adset_today_1136_raw
比べ方: 今日の 0〜8時台 ↔ 11/20〜12/10 の21日の同じ時刻（9時台は途中なので入れない）"""
import json, datetime, collections, statistics as st, re, math, csv, io
src = open('../../../product_tabs.py', encoding='utf-8').read(); i = src.index('COST = {'); COST = eval(src[i + 7:src.index('}', i) + 1])
S = json.load(open('shop_hourly_1120_1211_h10_raw.json'))['data']
j = lambda z: datetime.datetime.fromisoformat(z.replace('Z', '+00:00')) + datetime.timedelta(hours=9)
H = 10; T = '2026-12-11'
out = []
def pr(s=''): print(s); out.append(s)
so = collections.defaultdict(lambda: [0, 0.0]); sv = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in S['h']['tableData']['rows']:
    t = j(r['hour'])
    if t.hour <= H: x = so[t.date().isoformat()]; x[0] += int(r['orders']); x[1] += float(r['gross_sales']) + float(r['discounts'])
for r in S['v']['tableData']['rows']:
    t = j(r['hour'])
    if t.hour <= H: x = sv[t.date().isoformat()]; x[0] += int(r['sessions']); x[1] += int(r['sessions_with_cart_additions']); x[2] += int(r['sessions_that_reached_checkout']); x[3] += int(r['sessions_that_completed_checkout'])
mc = collections.defaultdict(lambda: [0.0, 0, 0])
raw = json.load(open('meta_hourly_1120_1211_h10_raw.json'))['data']['data'].split('\n')[1:]
for l in raw:
    if not l.strip(): continue
    d, h, c, im, cl = next(csv.reader(io.StringIO(l.strip())))
    if int(h[:2]) <= H: x = mc[d]; x[0] += float(c or 0); x[1] += int(im or 0); x[2] += int(cl or 0)
days = [d for d in sorted(mc) if d < T][-21:]; assert len(days) == 21 and days[0] == '2026-11-20', days
def line(name, f, fmt='{:.2f}'):
    v = f(T); xs = sorted(f(d) for d in days); low = sum(1 for x in xs if x < v)
    return f"  {name}: 今日 {fmt.format(v)}｜21日 {fmt.format(xs[0])}〜{fmt.format(xs[-1])}・中央値 {fmt.format(st.median(xs))}・今日より低い日 {low}/21"
pr(f'■ 今日 0〜{H}時台 ↔ 過去21日（{days[0][5:]}〜{days[-1][5:]}）の同じ時刻')
for a in [('売上÷広告費', lambda d: so[d][1] / mc[d][0], '{:.2f}'), ('注文', lambda d: so[d][0], '{:.0f}'), ('売上', lambda d: so[d][1], '{:,.0f}'),
          ('広告費', lambda d: mc[d][0], '{:,.0f}'), ('来訪', lambda d: sv[d][0], '{:,.0f}'), ('来訪あたり購入', lambda d: sv[d][3] / sv[d][0], '{:.2%}'),
          ('カートに入れる割合', lambda d: sv[d][1] / sv[d][0], '{:.2%}'), ('決済画面からの完了', lambda d: sv[d][3] / max(1, sv[d][2]), '{:.1%}'),
          ('1人呼ぶ値段', lambda d: mc[d][0] / mc[d][2], '{:.0f}'), ('CPM', lambda d: mc[d][0] / mc[d][1] * 1000, '{:,.0f}'),
          ('クリック率', lambda d: mc[d][2] / mc[d][1], '{:.2%}'), ('広告費1,000円あたりの来訪', lambda d: sv[d][0] / mc[d][0] * 1000, '{:.1f}')]:
    pr(line(*a))
d7 = days[-7:]; m = lambda f: sum(f(d) for d in d7) / 7
pois_le = lambda k, lam: sum(math.exp(-lam + i * math.log(lam) - math.lgamma(i + 1)) for i in range(int(k) + 1))
exp_v = sv[T][0] * m(lambda d: so[d][0]) / m(lambda d: sv[d][0]); exp_a = mc[T][0] * m(lambda d: so[d][0]) / m(lambda d: mc[d][0])
pr(f'  注文 {so[T][0]}: 7日（{d7[0][5:]}〜{d7[-1][5:]}）の同じ時刻の売れ方から — 広告費からの見込み {exp_a:.1f}件（この数以下 {pois_le(so[T][0], exp_a):.0%}）・来訪から {exp_v:.1f}件（{pois_le(so[T][0], exp_v):.0%}）')
pr(f'  来訪×3% ＝ {sv[T][0]*0.03:.1f}件 ↔ 実際 {so[T][0]}件（{so[T][0]/sv[T][0]:.2%}）')
full_o = collections.defaultdict(int)
for r in S['h']['tableData']['rows']: full_o[j(r['hour']).date().isoformat()] += int(r['orders'])
pr(f'  0〜{H}時台が1日の注文に占める割合（21日）: {sum(so[d][0] for d in days)/sum(full_o[d] for d in days):.1%}')
# 商品別
nm = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '', 1).strip()
prod = {nm(r['product_title']): r for r in S['p']['tableData']['rows'] if r['product_title'] and float(r['gross_sales'])}
CAMP = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', 'クリアビューレインガードフィルムv2': 'クリアビューレインガードフィルム', '快適マジックインソール v3': '快適マジックインソール', 'ディスペンサーv3': '壁掛けディスペンサー', '防風あったか裏起毛パンツv2': '防風あったか裏起毛パンツ', 'むくみ取りかっさv2': 'むくみ取りかっさ'}
ad = collections.defaultdict(lambda: [0.0, 0, 0, 0])
for c, a, cost, im, cl, atc, pur in json.load(open('meta_adset_today_1136_raw.json'))['data']['data'][1:]:
    k = CAMP.get(c, c); x = ad[k]; x[0] += cost or 0; x[1] += cl or 0; x[2] += atc or 0; x[3] += im or 0
pr('■ 商品別（今日 0時〜11:36・途中の数字）')
tot_gp = 0
for k, v in sorted(ad.items(), key=lambda kv: -kv[1][0]):
    r = prod.get(k); o = int(r['orders']) if r else 0; q = int(r['net_items_sold']) if r else 0; s = (float(r['gross_sales']) + float(r['discounts'])) if r else 0
    c = 752 if k == 'ナノガラス脱毛パッド' else COST.get(k, 0); tot_gp += (s - q * c) if r else 0
    pr(f"  {k}: {o}注文・広告費 {v[0]:,.0f}・クリック {v[1]}（1人 {v[0]/max(1,v[1]):.0f}円）・Meta カート {v[2]}" if k != 'カタログ全部（テスト）' else f"  {k}: 広告費 {v[0]:,.0f}・クリック {v[1]}")
for k, r in prod.items():
    if k not in ad:
        s = float(r['gross_sales']) + float(r['discounts']); tot_gp += s - int(r['net_items_sold']) * COST.get(k, 0); pr(f"  広告なし: {k} {r['orders']}注文 {r['net_items_sold']}個 {s:,.0f}円")
open('today_h10_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
