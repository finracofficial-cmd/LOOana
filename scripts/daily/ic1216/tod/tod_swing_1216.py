# -*- coding: utf-8 -*-
"""12/16 19時台 ユーザー「この時間帯によるCVRのぶれがどうすればいいのか考えてくれ」
保存済みのクエリ結果だけで数える（新しい取得なし）:
  ../h17/shop_dayhour_1125_1216_raw.json（Shopify 来訪・カート・決済画面・購入〔来訪の始まった時間〕と注文〔注文の時間〕・日×時）
  ../deep/meta_hourly_events_1125_1216_raw.json（Meta 広告費・表示・クリック・日×時）
基準の20日 = 11/25〜12/15（Meta の障害の 12/14 を除く）
① 時間帯ごとの買われ方と広告の値段（決まって悪い時間帯はあるか）
② ぶれの大きさは来訪の数で決まるか（1時間・3時間・1日）
③ 悪い時間のかたまりは次に続くか（見てから動いて間に合うか）
④ 見せる値段・1人呼ぶ値段が安い時間ほど買われないか
⑤ 悪い時間のかたまりに使ったお金（もし避けられたとしての上限）"""
import json, math, collections, statistics as st
def corr(x, y):
    n = len(x); mx, my = sum(x) / n, sum(y) / n
    sx = math.sqrt(sum((a - mx) ** 2 for a in x)); sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else float('nan')
sh = json.load(open('../h17/shop_dayhour_1125_1216_raw.json'))['data']
S = collections.defaultdict(lambda: [0, 0, 0, 0]); O = collections.defaultdict(int)
for r in sh['s']['tableData']['rows']:
    a = S[(r['day'], int(r['hour_of_day']))]
    for i, k in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): a[i] += int(r[k])
okey = [c['name'] for c in sh['o']['tableData']['columns']]
SA = collections.defaultdict(float)
for r in sh['o']['tableData']['rows']:
    O[(r['day'], int(r['hour_of_day']))] += int(r['orders'])
    if 'gross_sales' in r: SA[(r['day'], int(r['hour_of_day']))] += float(r['gross_sales']) + float(r.get('discounts', 0) or 0)
M = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for line in json.load(open('../deep/meta_hourly_events_1125_1216_raw.json'))['data']['data'].splitlines()[1:]:
    p = [x.strip().strip('"') for x in line.strip().split(',')]
    if len(p) < 5: continue
    h = int(p[1][:2]); a = M[(p[0], h)]
    f = lambda v: float(v) if v not in ('null', '') else 0.0
    a[0] += f(p[2]); a[1] += f(p[3]); a[2] += f(p[4])
base = [d for d in sorted({d for d, h in S}) if '2026-11-25' <= d <= '2026-12-15' and d != '2026-12-14']
out = []; P = out.append
P(f"# 基準の日数 {len(base)}（11/25〜12/15・12/14 を除く）")
BANDS = [('0〜5時台', range(0, 6)), ('6〜8時台', range(6, 9)), ('9〜12時台', range(9, 13)), ('13〜17時台', range(13, 18)), ('18〜23時台', range(18, 24))]
tot = [sum(S[(d, h)][i] for d in base for h in range(24)) for i in range(4)]
totO = sum(O[(d, h)] for d in base for h in range(24)); totC = sum(M[(d, h)][0] for d in base for h in range(24))
p_cart, p_buy, p_ord = tot[1] / tot[0], tot[3] / tot[0], totO / tot[0]
P("\n■ ① 時間帯ごと（20日の合計）")
P("  時間帯｜来訪/日｜カートに入れる｜来訪あたり購入（来た時間で数える）｜決済画面からの完了｜1人呼ぶ値段｜1,000回見せる値段｜クリック率｜広告費1万円あたりの購入｜広告費の割合｜日ごとの購入率の幅")
chi_c = chi_b = 0
for nm, hs in BANDS:
    n = sum(S[(d, h)][0] for d in base for h in hs); c = sum(S[(d, h)][1] for d in base for h in hs)
    k = sum(S[(d, h)][2] for d in base for h in hs); b = sum(S[(d, h)][3] for d in base for h in hs)
    cost = sum(M[(d, h)][0] for d in base for h in hs); imp = sum(M[(d, h)][1] for d in base for h in hs); clk = sum(M[(d, h)][2] for d in base for h in hs)
    chi_c += (c - n * p_cart) ** 2 / (n * p_cart * (1 - p_cart)); chi_b += (b - n * p_buy) ** 2 / (n * p_buy * (1 - p_buy))
    dayr = sorted(sum(S[(d, h)][3] for h in hs) / max(1, sum(S[(d, h)][0] for h in hs)) for d in base)
    P(f"  {nm}｜{n/len(base):.0f}｜{c/n:.2%}｜{b/n:.2%}（±2σ {2*math.sqrt(p_buy*(1-p_buy)/n):.2%}）｜{b/k:.0%}｜{cost/clk:.0f}円｜{cost/imp*1000:,.0f}円｜{clk/imp:.2%}｜{b/cost*10000:.2f}件｜{cost/totC:.0%}｜{dayr[0]:.1%}〜{dayr[-1]:.1%}（真ん中 {st.median(dayr):.1%}）")
P(f"  全体: カート {p_cart:.2%}・来訪あたり購入 {p_buy:.2%}・広告費1万円あたりの購入 {tot[3]/totC*10000:.2f}件")
P(f"  時間帯の差の大きさ（カイ二乗・自由度4・9.5 を超えると偶然では起きにくい）: カート {chi_c:.1f}・購入 {chi_b:.1f}")
# 1時間ずつ
P("\n  1時間ずつ（来訪あたり購入・広告費1万円あたりの購入）")
for h in range(24):
    n = sum(S[(d, h)][0] for d in base); b = sum(S[(d, h)][3] for d in base); c = sum(S[(d, h)][1] for d in base); cost = sum(M[(d, h)][0] for d in base); clk = sum(M[(d, h)][2] for d in base)
    z = (b - n * p_buy) / math.sqrt(n * p_buy * (1 - p_buy))
    P(f"   {h:>2}時台: 来訪/日 {n/len(base):>5.0f}・カート {c/n:.1%}・購入 {b/n:.2%}（{z:+.1f}σ）・1人 {cost/clk:.0f}円・1万円あたり {b/cost*10000:.2f}件")

P("\n■ ② ぶれの大きさ（実際のばらつき ÷ 数の少なさだけで出るばらつき）")
def disp(blocks):
    zc = []; zb = []; ns = []; bs = []
    for n, c, b, ec, eb in blocks:
        if n < 20: continue
        zc.append((c - ec) / math.sqrt(ec * (1 - p_cart))); zb.append((b - eb) / math.sqrt(eb * (1 - p_buy))); ns.append(n); bs.append(b)
    return st.pstdev(zc), st.pstdev(zb), st.mean(ns), st.mean(bs), len(zc)
# 時間帯ごとのふだんの割合を見込みに使う（時間帯の差を先に引く）
hr_c = {h: sum(S[(d, h)][1] for d in base) / sum(S[(d, h)][0] for d in base) for h in range(24)}
hr_b = {h: sum(S[(d, h)][3] for d in base) / sum(S[(d, h)][0] for d in base) for h in range(24)}
def blk(d, hs):
    n = sum(S[(d, h)][0] for h in hs); c = sum(S[(d, h)][1] for h in hs); b = sum(S[(d, h)][3] for h in hs)
    ec = sum(S[(d, h)][0] * hr_c[h] for h in hs); eb = sum(S[(d, h)][0] * hr_b[h] for h in hs)
    return n, c, b, ec, eb
for nm, step in (('1時間', 1), ('3時間', 3), ('6時間', 6), ('1日', 24)):
    bl = [blk(d, range(s, s + step)) for d in base for s in range(0, 24, step)]
    sc, sb, mn, mb, k = disp(bl)
    P(f"  {nm}: かたまり {k}個・来訪 平均 {mn:.0f}・購入 平均 {mb:.1f}件 → 数の少なさだけで出る購入のぶれ ±{1/math.sqrt(mb):.0%}｜実際÷偶然だけ: カート {sc:.2f}倍・購入 {sb:.2f}倍")

P("\n■ ③ 悪いかたまりは次に続くか（3時間ずつ・時間帯のふだんの割合を見込みに）")
seq = []
for d in base:
    for s in range(0, 24, 3): seq.append((d, s) + blk(d, range(s, s + 3)))
zc = [(c - ec) / math.sqrt(ec) if ec > 0 else 0 for d, s, n, c, b, ec, eb in seq]
pairs = [(zc[i], zc[i + 1]) for i in range(len(seq) - 1) if seq[i][2] >= 60 and seq[i + 1][2] >= 60 and (seq[i][0] == seq[i + 1][0] or seq[i][1] == 21)]
P(f"  3時間のカートの出方（見込みとの差）と、その次の3時間の相関: {corr([a for a, b in pairs], [b for a, b in pairs]):+.2f}（{len(pairs)}組）")
for thr in (0.6, 0.7):
    nxt = [seq[i + 1] for i in range(len(seq) - 1) if seq[i][2] >= 100 and seq[i][3] <= thr * seq[i][5] and (seq[i][0] == seq[i + 1][0] or seq[i][1] == 21)]
    cur = [seq[i] for i in range(len(seq) - 1) if seq[i][2] >= 100 and seq[i][3] <= thr * seq[i][5] and (seq[i][0] == seq[i + 1][0] or seq[i][1] == 21)]
    if not nxt: continue
    C, EC, B, EB = sum(x[3] for x in nxt), sum(x[5] for x in nxt), sum(x[4] for x in nxt), sum(x[6] for x in nxt)
    c0, e0 = sum(x[3] for x in cur), sum(x[5] for x in cur)
    P(f"  カートが見込みの {thr:.0%} 以下だった3時間（来訪100以上）{len(cur)}回: その3時間は見込みの {c0/e0:.0%} → 次の3時間はカート 見込みの {C/EC:.0%}（{C}/{EC:.0f}）・購入 見込みの {B/EB:.0%}（{B}/{EB:.0f}）｜次も 70% 以下だったのは {sum(1 for x in nxt if x[3] <= 0.7 * x[5])}回")
good = [seq[i + 1] for i in range(len(seq) - 1) if seq[i][2] >= 100 and seq[i][3] >= 1.4 * seq[i][5] and (seq[i][0] == seq[i + 1][0] or seq[i][1] == 21)]
if good: P(f"  逆にカートが見込みの 140% 以上だった3時間 {len(good)}回の次の3時間: カート 見込みの {sum(x[3] for x in good)/sum(x[5] for x in good):.0%}・購入 見込みの {sum(x[4] for x in good)/sum(x[6] for x in good):.0%}")
# 午前と午後
am = []; pm = []
for d in base:
    a = blk(d, range(0, 13)); b = blk(d, range(13, 24)); am.append(a[2] / a[4]); pm.append(b[2] / b[4])
P(f"  0〜12時台の購入の出方と 13〜23時台の購入の出方（日ごと）の相関: {corr(am, pm):+.2f}")
lo = sorted(range(len(base)), key=lambda i: am[i])[:5]
P("  午前がいちばん低かった5日の午後: " + '・'.join(f"{base[i][5:]} 午前 {am[i]:.2f} → 午後 {pm[i]:.2f}" for i in lo))
lo = sorted(range(len(base)), key=lambda i: pm[i])[:5]
P("  午後がいちばん低かった5日の午前: " + '・'.join(f"{base[i][5:]} 午前 {am[i]:.2f} → 午後 {pm[i]:.2f}" for i in lo))

P("\n■ ④ 安い時間ほど買われないか（1時間ずつ・時間帯のふだんの値との比・来訪40以上）")
hr_cpm = {h: sum(M[(d, h)][0] for d in base) / sum(M[(d, h)][1] for d in base) for h in range(24)}
hr_cpc = {h: sum(M[(d, h)][0] for d in base) / sum(M[(d, h)][2] for d in base) for h in range(24)}
xs1 = []; xs2 = []; ys = []; yb = []
for d in base:
    for s in range(0, 24, 3):
        hs = range(s, s + 3)
        n, c, b, ec, eb = blk(d, hs); cost = sum(M[(d, h)][0] for h in hs); imp = sum(M[(d, h)][1] for h in hs); clk = sum(M[(d, h)][2] for h in hs)
        if n < 100 or imp == 0 or clk == 0: continue
        ecpm = sum(M[(d, h)][1] * hr_cpm[h] for h in hs) / imp; ecpc = sum(M[(d, h)][2] * hr_cpc[h] for h in hs) / clk
        xs1.append(math.log((cost / imp) / ecpm)); xs2.append(math.log((cost / clk) / ecpc)); ys.append(c / ec); yb.append(b / eb)
P(f"  3時間のかたまり {len(ys)}個: 見せる値段（ふだん比）とカート（見込み比）の相関 {corr(xs1, ys):+.2f}・購入 {corr(xs1, yb):+.2f}｜1人呼ぶ値段（ふだん比）とカート {corr(xs2, ys):+.2f}・購入 {corr(xs2, yb):+.2f}")
q = sorted(range(len(ys)), key=lambda i: xs2[i]); k3 = len(q) // 3
for nm, idx in (('安く呼べた3分の1', q[:k3]), ('ふつう', q[k3:2 * k3]), ('高かった3分の1', q[2 * k3:])):
    P(f"   {nm}: 1人呼ぶ値段 ふだんの ×{math.exp(st.mean(xs2[i] for i in idx)):.2f}・カート 見込みの {st.mean(ys[i] for i in idx):.0%}・購入 見込みの {st.mean(yb[i] for i in idx):.0%}")

P("\n■ ⑤ 悪いかたまりに使ったお金（もし前もって分かって避けられたとしての上限）")
bad = [(d, s, n, c, b, ec, eb) for d, s, n, c, b, ec, eb in seq if n >= 100 and c <= 0.6 * ec]
cb = sum(sum(M[(d, h)][0] for h in range(s, s + 3)) for d, s, *_ in bad)
P(f"  カートが見込みの 60% 以下だった3時間: {len(bad)}/{len([x for x in seq if x[2] >= 100])}個・広告費 {cb:,.0f}円（20日の広告費 {totC:,.0f}円の {cb/totC:.1%}）・購入 {sum(x[4] for x in bad)}件（見込み {sum(x[6] for x in bad):.0f}件）")
P("   日付と時間: " + '・'.join(f"{d[5:]} {s}〜{s+2}時台（{c}/{ec:.0f}）" for d, s, n, c, b, ec, eb in bad))
# 今日
P("\n■ 参考: 今日 12/16（0〜17時台・3時間ずつ）")
for s in range(0, 18, 3):
    n, c, b, ec, eb = blk('2026-12-16', range(s, s + 3))
    P(f"   {s}〜{s+2}時台: 来訪 {n}・カート {c}（見込み {ec:.1f}）・購入 {b}（見込み {eb:.1f}）")
open('tod_swing_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))

# ⑥ 追記: 1注文の粗利（目安）と、悪いかたまりを全部避けられたとしての損得・自分で見分ける幅
out2 = []; Q = out2.append
net = sum(SA[(d, h)] for d in base for h in range(24)); GM = 0.736   # 粗利率 73.6%（CLAUDE.md・利益率30%の項）
gp = net / totO * GM
Q(f"\n■ ⑥ 1注文の売上（値引後）{net/totO:,.0f}円 × 粗利率 73.6% ＝ 1注文の粗利 約{gp:,.0f}円（目安）")
bb = sum(x[4] for x in bad); eb_ = sum(x[6] for x in bad)
Q(f"  悪い3時間 {len(bad)}回を全部前もって止められたとしたら: 広告費 −{cb:,.0f}円・粗利 −{bb*gp:,.0f}円 → 20日で +{cb-bb*gp:,.0f}円＝1日 +{(cb-bb*gp)/len(base):,.0f}円")
Q(f"  ふだんどおり売れていたとしたら: 購入 +{eb_-bb:.0f}件 × {gp:,.0f}円 ＝ 20日で +{(eb_-bb)*gp:,.0f}円＝1日 +{(eb_-bb)*gp/len(base):,.0f}円")
Q("  見分ける幅（注文の見込み ＝ 来訪 × 3%・ふつうの幅 ＝ 見込み ± 2×√見込み）")
for n in (100, 200, 361, 500, 1000, 2000):
    e = n * 0.03; Q(f"   来訪 {n:>5,} → 見込み {e:.0f}件・幅 {max(0, e-2*math.sqrt(e)):.0f}〜{e+2*math.sqrt(e):.0f}件")
Q(f"  来る人が2倍なら1時間のぶれ ±{1/math.sqrt(2.7):.0%} → ±{1/math.sqrt(5.4):.0%}・1日 ±{1/math.sqrt(65.3):.0%} → ±{1/math.sqrt(130.6):.0%}｜利益のぶれの倍数（倍率÷(倍率−1)）: 1.4 → {1.4/0.4:.1f}倍・1.7 → {1.7/0.7:.1f}倍")
open('tod_swing_1216.txt', 'a', encoding='utf-8').write('\n'.join(out2) + '\n'); print('\n'.join(out2))
