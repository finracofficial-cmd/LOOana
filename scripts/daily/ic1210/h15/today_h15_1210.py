# -*- coding: utf-8 -*-
"""12/10 16:0x ユーザー「あれ、なんか良くなってきたぞ」（もとは 11:3x の「なんでこんなわるい？」のスクリプト）。日中の数字＝予算の提案はしない。
入力（どれも 07:0x の取得そのまま）: shop_hourly_1119_1210_raw（h＝売上の時間別・v＝来訪の時間別・p＝今日の商品別）・meta_hourly_1119_1210_raw（アカウントの時間別）・meta_adset_today_0707_raw（今日の広告セット別）
比べ方: 今日の 0〜6時台 ↔ 11/19〜12/09 の21日の同じ時刻（11時台は途中なので入れない）"""
import json, datetime, collections, statistics as st, re, math
src = open('../../../product_tabs.py', encoding='utf-8').read(); i = src.index('COST = {'); COST = eval(src[i + 7:src.index('}', i) + 1])
P = lambda f: json.load(open(f))
S = P('shop_hourly_1119_1210_h15_raw.json')['data']
j = lambda z: datetime.datetime.fromisoformat(z.replace('Z', '+00:00')) + datetime.timedelta(hours=9)
H = 15; T = '2026-12-10'
out = []
def pr(s=''): print(s); out.append(s)
so = collections.defaultdict(lambda: [0, 0.0]); sv = collections.defaultdict(lambda: [0, 0, 0])
for r in S['h']['tableData']['rows']:
    t = j(r['hour'])
    if t.hour <= H: x = so[t.date().isoformat()]; x[0] += int(r['orders']); x[1] += float(r['gross_sales']) + float(r['discounts'])
for r in S['v']['tableData']['rows']:
    t = j(r['hour'])
    if t.hour <= H: x = sv[t.date().isoformat()]; x[0] += int(r['sessions']); x[1] += int(r['sessions_with_cart_additions']); x[2] += int(r['sessions_that_completed_checkout'])
mc = collections.defaultdict(lambda: [0.0, 0, 0]); mh = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0, 0]))
for d, h, c, im, cl in P('meta_hourly_1119_1210_h15_raw.json')['data']['data'][1:]:
    if int(h[:2]) <= H:
        x = mc[d]; x[0] += c or 0; x[1] += im or 0; x[2] += cl or 0
        y = mh[d][int(h[:2])]; y[0] += c or 0; y[1] += im or 0; y[2] += cl or 0
days = [d for d in sorted(mc) if d < T][-21:]; assert len(days) == 21 and days[0] == '2026-11-19', days
def line(name, f, fmt='{:.2f}'):
    v = f(T); xs = sorted(f(d) for d in days); low = sum(1 for x in xs if x < v)
    return f"  {name}: 今日 {fmt.format(v)}｜21日 {fmt.format(xs[0])}〜{fmt.format(xs[-1])}・中央値 {fmt.format(st.median(xs))}・今日より低い日 {low}/21"
pr(f'■ 今日 0〜{H}時台 ↔ 過去21日（{days[0][5:]}〜{days[-1][5:]}）の同じ時刻')
for a in [('売上÷広告費', lambda d: so[d][1] / mc[d][0], '{:.2f}'), ('注文', lambda d: so[d][0], '{:.0f}'), ('売上', lambda d: so[d][1], '{:,.0f}'),
          ('広告費', lambda d: mc[d][0], '{:,.0f}'), ('来訪', lambda d: sv[d][0], '{:,.0f}'), ('来訪あたり購入', lambda d: sv[d][2] / sv[d][0], '{:.2%}'),
          ('カートに入れる割合', lambda d: sv[d][1] / sv[d][0], '{:.2%}'), ('1人呼ぶ値段（クリック1回）', lambda d: mc[d][0] / mc[d][2], '{:.0f}'),
          ('CPM', lambda d: mc[d][0] / mc[d][1] * 1000, '{:,.0f}'), ('クリック率', lambda d: mc[d][2] / mc[d][1], '{:.2%}'), ('広告費1,000円あたりの来訪', lambda d: sv[d][0] / mc[d][0] * 1000, '{:.1f}')]:
    pr(line(*a))
d7 = days[-7:]; m = lambda f: sum(f(d) for d in d7) / 7
pois_le = lambda k, lam: sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k + 1))
exp_v = sv[T][0] * m(lambda d: so[d][0]) / m(lambda d: sv[d][0]); exp_a = mc[T][0] * m(lambda d: so[d][0]) / m(lambda d: mc[d][0]); exp_c = mc[T][2] * m(lambda d: so[d][0]) / m(lambda d: mc[d][2])
pr(f'  注文 {so[T][0]}: 7日（{d7[0][5:]}〜{d7[-1][5:]}）の同じ時刻の売れ方から — 広告費からの見込み {exp_a:.1f}件（この数以下 {pois_le(so[T][0], exp_a):.0%}）・クリックから {exp_c:.1f}件（{pois_le(so[T][0], exp_c):.0%}）・来訪から {exp_v:.1f}件（{pois_le(so[T][0], exp_v):.0%}）')
pr(f'  21日で 0〜{H}時台の注文がこの数以下だった日: {sum(1 for d in days if so[d][0] <= so[T][0])}日（{", ".join(d[5:] + "=" + str(so[d][0]) for d in days if so[d][0] <= so[T][0] + 1)}）')
# 1日の中で 0〜6時台が占める割合（過去21日）＝この時間で1日の何割が決まるか
full_o = collections.defaultdict(int); full_c = collections.defaultdict(float)
for r in S['h']['tableData']['rows']:
    t = j(r['hour']); full_o[t.date().isoformat()] += int(r['orders'])
for d, h, c, im, cl in P('meta_hourly_1119_1210_h15_raw.json')['data']['data'][1:]: full_c[d] += c or 0
pr(f'  0〜{H}時台が1日に占める割合（21日の合計）: 注文 {sum(so[d][0] for d in days)/sum(full_o[d] for d in days):.1%}・広告費 {sum(mc[d][0] for d in days)/sum(full_c[d] for d in days):.1%}')
# 0〜6時台の注文数と、その日の終日の売上÷広告費のつながり
import statistics
xs = [so[d][0] / mc[d][0] * 10000 for d in days]; ys = []
for d in days:
    tot_s = sum(float(r['gross_sales']) + float(r['discounts']) for r in S['h']['tableData']['rows'] if j(r['hour']).date().isoformat() == d)
    ys.append(tot_s / full_c[d])
mx, my = statistics.mean(xs), statistics.mean(ys)
cor = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
pr(f'  朝（0〜{H}時台）の広告費1万円あたり注文 と その日の終日の売上÷広告費 の相関（21日）: {cor:+.2f}')
low3 = sorted(days, key=lambda d: so[d][0] / mc[d][0])[:5]
pr('  朝の注文が少なかった5日の終日の売上÷広告費: ' + '・'.join(f'{d[5:]} 朝{so[d][0]}件 → {ys[days.index(d)]:.2f}' for d in low3) + f'（21日の中央値 {statistics.median(ys):.2f}）')
# 時間ごと（今日 ↔ 7日の平均）
pr(f'  時間ごとの クリック1回・クリック率（今日｜7日の平均）:')
for h in range(H + 1):
    a = mh[T][h]; b = [sum(mh[d][h][i] for d in d7) / 7 for i in range(3)]
    pr(f'    {h}時台: 広告費 {a[0]:,.0f}｜{b[0]:,.0f}・クリック {a[2]}｜{b[2]:.0f}・1人 {a[0]/max(1,a[2]):.0f}｜{b[0]/max(1,b[2]):.0f}円・クリック率 {a[2]/max(1,a[1]):.2%}｜{b[2]/max(1,b[1]):.2%}')
# 商品別（今日 0時〜16:0x）
nm = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '', 1).strip()
prod = {nm(r['product_title']): r for r in S['p']['tableData']['rows'] if r['product_title'] and float(r['gross_sales'])}
CAMP = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', 'クリアビューレインガードフィルムv2': 'クリアビューレインガードフィルム', '快適マジックインソール v3': '快適マジックインソール', 'ディスペンサーv3': '壁掛けディスペンサー'}
ad = collections.defaultdict(lambda: [0.0, 0, 0, 0, 0])
for c, a, cost, im, cl, atc, pur in P('meta_adset_today_1604_raw.json')['data']['data'][1:]:
    k = CAMP.get(c, c); x = ad[k]; x[0] += cost or 0; x[1] += cl or 0; x[2] += atc or 0; x[3] += pur or 0; x[4] += im or 0
pr('■ 商品別（今日 0時〜16:0x・途中の数字）: 注文・広告費・クリック・1人呼ぶ値段・Meta のカート')
tot_gp = 0; tot_ad = sum(v[0] for v in ad.values())
for k, v in sorted(ad.items(), key=lambda kv: -kv[1][0]):
    r = prod.get(k); o = int(r['orders']) if r else 0; q = int(r['net_items_sold']) if r else 0; s = (float(r['gross_sales']) + float(r['discounts'])) if r else 0
    c = 752 if k == 'ナノガラス脱毛パッド' else COST.get(k, 0); gp = s - q * c if r else 0; tot_gp += gp
    pr(f"  {k}: {o}注文・広告費 {v[0]:,.0f}・クリック {v[1]}（1人 {v[0]/max(1,v[1]):.0f}円）・Meta カート {v[2]}" if k != 'カタログ全部（テスト）' else f"  {k}: 広告費 {v[0]:,.0f}・クリック {v[1]}・Meta 購入 {v[3]}（商品の行に入る）")
for k, r in prod.items():
    if k not in ad:
        s = float(r['gross_sales']) + float(r['discounts']); tot_gp += s - int(r['net_items_sold']) * COST.get(k, 0); pr(f"  広告なし: {k} {r['orders']}注文 {r['net_items_sold']}個 {s:,.0f}円")
pr(f'  店全体（途中）: 粗利 {tot_gp:,.0f}・広告費 {tot_ad:,.0f}・倍率 {tot_gp/tot_ad:.2f}・利益 {tot_gp-tot_ad:+,.0f}')
open('today_h15_1210.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
# 追加: 決済画面まで来た人と完了・時間ごとの来訪と注文（今日｜7日の平均）
sc = collections.defaultdict(lambda: [0, 0]); hv = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for r in S['v']['tableData']['rows']:
    t = j(r['hour']); d = t.date().isoformat()
    if t.hour <= H: x = sc[d]; x[0] += int(r['sessions_that_reached_checkout']); x[1] += int(r['sessions_that_completed_checkout'])
    y = hv[d][t.hour]; y[0] += int(r['sessions']); y[1] += int(r['sessions_with_cart_additions']); y[2] += int(r['sessions_that_completed_checkout'])
ho = collections.defaultdict(lambda: collections.defaultdict(int))
for r in S['h']['tableData']['rows']:
    t = j(r['hour']); ho[t.date().isoformat()][t.hour] += int(r['orders'])
pr(line('決済画面に来た人の完了率', lambda d: sc[d][1] / max(1, sc[d][0]), '{:.1%}'))
pr(f'  今日 決済画面 {sc[T][0]}人・完了 {sc[T][1]}')
pr('  時間ごとの 来訪・カート・注文・Meta クリック（今日｜7日の平均）:')
for h in range(H + 1):
    b = [sum(hv[d][h][i] for d in d7) / 7 for i in range(3)]; bo = sum(ho[d][h] for d in d7) / 7; bc = sum(mh[d][h][2] for d in d7) / 7
    pr(f'    {h}時台: 来訪 {hv[T][h][0]}｜{b[0]:.0f}・カート {hv[T][h][1]}｜{b[1]:.1f}・注文 {ho[T][h]}｜{bo:.1f}・クリック {mh[T][h][2]}｜{bc:.0f}・来訪÷クリック {hv[T][h][0]/max(1,mh[T][h][2]):.2f}｜{b[0]/max(1,bc):.2f}')
open('today_h15_1210.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')

# ---- 追加（16:0x）: 持ち直したか。来訪×3% の目安・時間帯ごと・ナノガラス脱毛パッド
pr('■ 来訪×3% の目安（ユーザーの物差し）と時間帯ごと（今日）')
def seg(a, b):
    vs = sum(hv[T][h][0] for h in range(a, b + 1)); ca = sum(hv[T][h][1] for h in range(a, b + 1)); o = sum(ho[T][h] for h in range(a, b + 1))
    sp = sum(mh[T][h][0] for h in range(a, b + 1)); cl = sum(mh[T][h][2] for h in range(a, b + 1))
    sal = sum(float(r['gross_sales']) + float(r['discounts']) for r in S['h']['tableData']['rows'] if j(r['hour']).date().isoformat() == T and a <= j(r['hour']).hour <= b)
    return vs, ca, o, sp, cl, sal
for nm_, a, b in [('0〜6時台', 0, 6), ('7〜13時台', 7, 13), ('14〜15時台', 14, 15), ('0〜15時台', 0, 15), ('7〜15時台', 7, 15)]:
    vs, ca, o, sp, cl, sal = seg(a, b)
    o7 = sum(ho[d][h] for d in d7 for h in range(a, b + 1)) / 7; v7 = sum(hv[d][h][0] for d in d7 for h in range(a, b + 1)) / 7
    s7 = sum(float(r['gross_sales']) + float(r['discounts']) for r in S['h']['tableData']['rows'] if j(r['hour']).date().isoformat() in d7 and a <= j(r['hour']).hour <= b) / 7
    c7 = sum(mh[d][h][0] for d in d7 for h in range(a, b + 1)) / 7
    pr(f'  {nm_}: 来訪 {vs}・注文 {o}（来訪×3% ＝ {vs*0.03:.1f}・実際 {o/vs:.2%}）・カート {ca/vs:.1%}・売上 {sal:,.0f}・広告費 {sp:,.0f}・売上÷広告費 {sal/sp:.2f}・1人 {sp/max(1,cl):.0f}円｜7日の平均 注文 {o7:.1f}・来訪 {v7:.0f}・売上÷広告費 {s7/c7:.2f}')
def seg_d(d, a, b):
    o = sum(ho[d][h] for h in range(a, b + 1)); sp = sum(mh[d][h][0] for h in range(a, b + 1)); vs = sum(hv[d][h][0] for h in range(a, b + 1))
    sal = sum(float(r['gross_sales']) + float(r['discounts']) for r in S['h']['tableData']['rows'] if j(r['hour']).date().isoformat() == d and a <= j(r['hour']).hour <= b)
    return o, sp, vs, sal
for a, b in [(14, 15), (11, 15), (7, 15)]:
    t_ = seg_d(T, a, b); xs = [seg_d(d, a, b) for d in days]
    lo = sum(1 for x in xs if x[0] < t_[0]); lr = sum(1 for x in xs if x[3] / x[1] < t_[3] / t_[1])
    lam = t_[1] * sum(x[0] for x in xs[-7:]) / sum(x[1] for x in xs[-7:])
    pge = 1 - pois_le(t_[0] - 1, lam) if t_[0] > 0 else 1.0
    pr(f'  {a}〜{b}時台だけ: 注文 {t_[0]}（21日 {min(x[0] for x in xs)}〜{max(x[0] for x in xs)}・中央値 {st.median([x[0] for x in xs]):.0f}・今日より少ない日 {lo}/21）・売上÷広告費 {t_[3]/t_[1]:.2f}（21日 {min(x[3]/x[1] for x in xs):.2f}〜{max(x[3]/x[1] for x in xs):.2f}・中央値 {st.median([x[3]/x[1] for x in xs]):.2f}・今日より低い日 {lr}/21）・広告費からの見込み {lam:.1f}件（この数以上 {pge:.0%}・この数以下 {pois_le(t_[0], lam):.0%}）')
pr('■ ナノガラス脱毛パッド（商品ページから入った来訪・商品の注文）')
nh = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in S['nh']['tableData']['rows']:
    t = j(r['hour']); x = nh[(t.date().isoformat(), t.hour)]
    x[0] += int(r['sessions']); x[1] += int(r['sessions_with_cart_additions']); x[2] += int(r['sessions_that_reached_checkout']); x[3] += int(r['sessions_that_completed_checkout'])
npo = collections.defaultdict(lambda: [0, 0, 0.0])
for r in S['np']['tableData']['rows']:
    t = j(r['hour']); x = npo[(t.date().isoformat(), t.hour)]; x[0] += int(r['orders']); x[1] += int(r['net_items_sold']); x[2] += float(r['gross_sales']) + float(r['discounts'])
def nseg(lbl, keys):
    a = [sum(nh[k][i] for k in keys) for i in range(4)]; o = sum(npo[k][0] for k in keys); q = sum(npo[k][1] for k in keys); s = sum(npo[k][2] for k in keys)
    pr(f'  {lbl}: 来訪 {a[0]}・カート {a[1]}（{a[1]/max(1,a[0]):.1%}）・決済画面 {a[2]}・購入 {a[3]}（決済画面からの完了 {a[3]/max(1,a[2]):.0%}・来訪あたり {a[3]/max(1,a[0]):.2%}）｜商品の注文 {o}件 {q}個 {s:,.0f}円')
    return a, o
nseg('12/09 0〜8時台', [('2026-12-09', h) for h in range(0, 9)])
nseg('12/09 9〜23時台', [('2026-12-09', h) for h in range(9, 24)])
nseg('12/10 0〜8時台', [(T, h) for h in range(0, 9)])
nseg('12/10 9〜13時台', [(T, h) for h in range(9, 14)])
nseg('12/10 14〜15時台', [(T, h) for h in range(14, 16)])
nseg('12/10 0〜15時台', [(T, h) for h in range(0, 16)])
nseg('12/09 9時〜12/10 13時台（落ちていた間）', [('2026-12-09', h) for h in range(9, 24)] + [(T, h) for h in range(0, 14)])
pr('  今日の時間ごと（来訪/カート/決済画面/購入｜商品の注文）: ' + '・'.join(f"{h}時 {nh[(T,h)][0]}/{nh[(T,h)][1]}/{nh[(T,h)][2]}/{nh[(T,h)][3]}｜{npo[(T,h)][0]}" for h in range(7, 17)))
pr('  印（utm_content）つきの今日の注文: ' + '・'.join(f"{r['order_utm_content']} {r['orders']}注文 {r['net_items_sold']}個 {float(r['gross_sales'])+float(r['discounts']):,.0f}円" for r in S['nu']['tableData']['rows']))
for c, a, cost, im, cl, atc, pur in P('meta_adset_today_1604_raw.json')['data']['data'][1:]:
    if c == 'ナノガラス脱毛パッド': pr(f'  Meta {a}: 広告費 {cost:,.0f}・クリック {cl}（1人 {cost/max(1,cl or 0):.0f}円）・カート {atc}・購入 {pur}')
pr('■ 12時からの注文（時刻・払い方・金額・商品）')
import datetime as dt
for n in sorted(S['od']['nodes'], key=lambda n: n['createdAt']):
    t = dt.datetime.fromisoformat(n['createdAt'].replace('Z', '+00:00')) + dt.timedelta(hours=9)
    items = '＋'.join(f"{nm(l['title'])}×{l['quantity']}" for l in n['lineItems']['nodes'])
    pr(f"  {t:%H:%M} {n['name']} {'/'.join(n['paymentGatewayNames'])} {float(n['totalPriceSet']['shopMoney']['amount']):,.0f}円 {items}")
open('today_h15_1210.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
