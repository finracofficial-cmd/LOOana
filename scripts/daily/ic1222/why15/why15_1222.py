# -*- coding: utf-8 -*-
"""12/22 15時 ユーザー「なんでこんな今日悪いのかの原因を究明して。クリスマス商戦、年末商戦で他のモールやサイトに購買意欲をとられてるかとしか想像つかない」
①0〜13時台の注文の不足を 広告費・1人呼ぶ値段・買う割合 に分ける ②モールのセールがある日・無い日で来た100人の注文を比べる（ページの顔ぶれをそろえた値も）
③11〜14時台の落ち込みが、この3週間でどのくらい珍しいか ④広告の届き先（配信面・年代×性別）が変わったか。出力 why15_1222.txt"""
import json, math, collections, statistics as st, datetime, csv, io
D = '/home/user/LOOana/scripts/daily/ic1222/why15/'; H = '/home/user/LOOana/scripts/daily/ic1222/h14/'
def L(p):
    d = json.load(open(p)); return d.get('data', d)
def rows(d, k): return d[k]['tableData']['rows']
I = lambda x: int(float(x or 0))
le = lambda k, m: sum(math.exp(-m) * m ** i / math.factorial(i) for i in range(k + 1))
out = []; P = lambda s='': out.append(s)
T = '2026-12-22'
# ---- ① 不足の分け方（0〜13時台・12/14 を除く20日の平均との比） ----
S = L(H + 'shop_h14_raw.json'); n = {r['day']: I(r['sessions']) for r in rows(S, 's14')}; o = {r['day']: I(r['orders']) for r in rows(S, 'o14')}
M = collections.defaultdict(lambda: [0.0] * 3)
def feed(f, only=None, skip=None):
    for l in json.load(open(H + f))['data']['data'].splitlines()[1:]:
        d, h, rest = l.strip().split(',', 2); hh = int(h.strip('"')[:2])
        if (only and d != only) or (skip and d == skip) or hh > 13: continue
        v = [0 if x == 'null' else float(x) for x in rest.split(',')]
        for i in range(3): M[d][i] += v[i]
feed('meta_hourly_1201_1222_raw.json', skip=T); feed('meta_hourly_today_1437_raw.json', only=T)
days = [d for d in sorted(n) if d < T and d != '2026-12-14']; assert len(days) == 20
mean = lambda f: sum(f(d) for d in days) / 20
b = dict(sp=mean(lambda d: M[d][0]), ck=mean(lambda d: M[d][2]), se=mean(lambda d: n[d]), od=mean(lambda d: o[d]))
t = dict(sp=M[T][0], ck=M[T][2], se=n[T], od=o[T])
fac = {'広告費（日予算を減らした分）': t['sp'] / b['sp'], '1人呼ぶ値段（クリック1回）': (b['sp'] / b['ck']) / (t['sp'] / t['ck']),
       '来訪 ÷ クリック（広告以外で来た人）': (t['se'] / t['ck']) / (b['se'] / b['ck']), '来た人の買う割合': (t['od'] / t['se']) / (b['od'] / b['se'])}
W = (t['od'] - b['od']) / math.log(t['od'] / b['od'])
P('■ ① 0〜13時台の注文の不足（今日 ↔ 12/01〜12/21 の20日の平均・12/14 を除く）')
P(f"  注文 {b['od']:.1f} → {t['od']}（{t['od']-b['od']:+.1f}件）｜広告費 {b['sp']:,.0f} → {t['sp']:,.0f}｜1人呼ぶ値段 {b['sp']/b['ck']:.1f} → {t['sp']/t['ck']:.1f}円｜来訪 {b['se']:,.0f} → {t['se']}｜来た100人の注文 {b['od']/b['se']*100:.2f} → {t['od']/t['se']*100:.2f}件")
for k, v in fac.items(): P(f"  {k}: ×{v:.2f} ＝ {W*math.log(v):+.1f}件")
# 人数の分・買わなかった分（ふだんの割合で買われていたら、と置いた目安。粗利率 73.6%・今日の粗利は商品ごとの原価）
NET = {r['day']: float(r['gross_sales']) + float(r['discounts']) for r in rows(S, 'o14')}
gr = .736; aov = sum(NET[d] for d in days) / sum(o[d] for d in days); rate = b['od'] / b['se']; gp_now = 74207 - (4980 - 1214)   # 14:44 の1注文を除いて 0〜13時台にそろえる
p0 = b['od'] * aov * gr - b['sp']; p1 = t['se'] * rate * aov * gr - t['sp']; p2 = gp_now - t['sp']
P(f"  人数で分けると: ふだん {b['od']:.0f}件・利益（目安）{p0:+,.0f} → 来た人が少ない分 {t['se']*rate-b['od']:+.1f}件・{p1-p0:+,.0f} → 来た人が買わなかった分 {t['od']-t['se']*rate:+.1f}件・{p2-p1:+,.0f} → 今日 {t['od']}件・{p2:+,.0f}（1注文の売上 ふだん {aov:,.0f}円）")
P(f"    来た人が少ない分のうち、広告費を減らした分（ふだんの倍率 {b['od']*aov*gr/b['sp']:.2f} のまま減らした場合）{(t['sp']-b['sp'])*(b['od']*aov*gr/b['sp']-1):+,.0f}・残りは1人呼ぶ値段など")
# 時間で分けた不足
DH = L(H + 'shop_dayhour_1201_1222_raw.json'); hh = {(r['day'], I(r['hour_of_day'])): [I(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')] for r in rows(DH, 'dh')}
N = L(D + 'shop_now_1500_raw.json'); hs = {I(r['hour_of_day']): [I(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')] for r in rows(N, 'hs')}; ho = {I(r['hour_of_day']): I(r['orders']) for r in rows(N, 'ho')}
P(); P('■ 時間のかたまり（今日 ↔ 12/01〜12/21 の同じ時間の割合からの見込み）')
for a, z in ((0, 10), (11, 14)):
    q = range(a, z + 1); s = [sum(hs.get(h, [0] * 4)[j] for h in q) for j in range(4)]; od = sum(ho.get(h, 0) for h in q)
    B = [sum(hh.get((d, h), [0] * 4)[j] for d in days for h in q) for j in range(4)]
    P(f"  {a}〜{z}時台: 来訪 {s[0]}・カート {s[1]}（見込み {s[0]*B[1]/B[0]:.1f}・この数以下 {le(s[1], s[0]*B[1]/B[0]):.2%}）・注文 {od}（見込み {s[0]*B[3]/B[0]:.1f}・{le(od, s[0]*B[3]/B[0]):.1%}）｜ふだん カート {B[1]/B[0]:.2%}・注文 {B[3]/B[0]:.2%}")
# ---- ③ 4時間の窓で、どのくらい珍しいか ----
P(); P('■ ③ 続く4時間の窓（12/01〜12/21・12/14 を除く・時間帯ごとの割合からの見込み）で、今日の11〜14時台と同じくらい少なかった窓')
hr = {h: [sum(hh.get((d, h), [0] * 4)[j] for d in days) for j in range(4)] for h in range(24)}
seq = [(d, h) for d in days for h in range(24)]
exp_t = sum(hs[h][0] * hr[h][1] / hr[h][0] for h in range(11, 15)); c_t = sum(hs[h][1] for h in range(11, 15)); eo_t = sum(hs[h][0] * hr[h][3] / hr[h][0] for h in range(11, 15)); o_t = sum(ho.get(h, 0) for h in range(11, 15))
P(f"  今日 11〜14時台: カート {c_t}/{exp_t:.1f}（×{c_t/exp_t:.2f}・この数以下 {le(c_t, exp_t):.2%}）・注文 {o_t}/{eo_t:.1f}（×{o_t/eo_t:.2f}・{le(o_t, eo_t):.1%}）")
hits = []; tot = 0
for d in days:
    for a in range(0, 21):
        q = range(a, a + 4); e = sum(hh.get((d, h), [0] * 4)[0] * hr[h][1] / hr[h][0] for h in q); c = sum(hh.get((d, h), [0] * 4)[1] for h in q); eo = sum(hh.get((d, h), [0] * 4)[0] * hr[h][3] / hr[h][0] for h in q); od = sum(hh.get((d, h), [0] * 4)[3] for h in q)
        if e < 8: continue
        tot += 1
        if le(c, e) <= 0.02 or le(od, eo) <= 0.02:
            nx = range(a + 4, min(a + 8, 24)); en = sum(hh.get((d, h), [0] * 4)[0] * hr[h][1] / hr[h][0] for h in nx); cn = sum(hh.get((d, h), [0] * 4)[1] for h in nx); eon = sum(hh.get((d, h), [0] * 4)[0] * hr[h][3] / hr[h][0] for h in nx); on = sum(hh.get((d, h), [0] * 4)[3] for h in nx)
            hits.append((d, a, c, e, od, eo, cn, en, on, eon))
P(f"  見込みのカートが8以上の窓 {tot} 個のうち、カートか注文が『この数以下 2%』だった窓 {len(hits)} 個（{len(set(x[0] for x in hits))} 日）")
for d, a, c, e, od, eo, cn, en, on, eon in hits: P(f"    {d[5:]} {a}〜{a+3}時台: カート {c}/{e:.1f}・注文 {od}/{eo:.1f} → 次の4時間 カート {cn}/{en:.1f}・注文 {on}/{eon:.1f}")
# iPhone × Instagram の 11〜14時台
G = L(D + 'shop_ig_days_raw.json'); ig = {r['day']: (I(r['sessions']), I(r['sessions_with_cart_additions']), I(r['sessions_that_completed_checkout']), float(r['bounce_rate'])) for r in rows(G, 'ig')}
al = {r['day']: (I(r['sessions']), I(r['sessions_with_cart_additions']), I(r.get('sessions_that_completed_checkout')), float(r['bounce_rate'])) for r in rows(G, 'al')}
P(); P('■ 11〜14時台を日ごとに（全部の来訪｜iPhone×Instagram）: 来訪・カート・完了・何もせずに帰った割合')
for d in sorted(al): P(f"    {d[5:]}: {al[d][0]}・{al[d][1]}（{al[d][1]/al[d][0]:.1%}）・{al[d][2]}・{al[d][3]:.1%}｜{ig[d][0]}・{ig[d][1]}（{ig[d][1]/ig[d][0]:.1%}）・{ig[d][2]}・{ig[d][3]:.1%}")
dd = [d for d in al if d != T and d != '2026-12-14']
P(f"  カートに入れる割合が今日より低い日: 全部 {sum(al[d][1]/al[d][0] < al[T][1]/al[T][0] for d in dd)}/{len(dd)}・iPhone×Instagram {sum(ig[d][1]/ig[d][0] < ig[T][1]/ig[T][0] for d in dd)}/{len(dd)}｜何もせずに帰った割合が今日より高い日: 全部 {sum(al[d][3] > al[T][3] for d in dd)}/{len(dd)}・iPhone×Instagram {sum(ig[d][3] > ig[T][3] for d in dd)}/{len(dd)}")
# ---- ② モールのセール ----
F = L(D + 'shop_sales_today_1450_raw.json'); fd = {r['day']: [I(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')] for r in rows(F, 'fd')}
def rng(a, z):
    a = datetime.date.fromisoformat('2026-' + a); z = datetime.date.fromisoformat('2026-' + z); r = []
    while a <= z: r.append(a.isoformat()); a += datetime.timedelta(1)
    return r
# 日程（外の資料）: 楽天ブラックフライデー 11/19 20:00〜11/25 1:59／Amazon ブラックフライデー 11/27〜12/7／楽天スーパーSALE 12/4 20:00〜12/11 1:59／Amazon クリスマスSale 12/17〜12/23・Yahoo! 超PayPay祭 12/18〜12/20・楽天大感謝祭 12/19 20:00〜12/24 1:59
OLD = json.load(open('/home/user/LOOana/scripts/daily/o1211/sess_daily_1004_1211.json'))
for r in OLD['rows']:
    if r[0] not in fd: fd[r[0]] = [I(x) for x in r[1:5]]
    elif r[0] >= '2026-11-20': assert abs(fd[r[0]][0] - I(r[1])) <= 5, (r, fd[r[0]])
PER = [('11/12〜11/18 セールなし', '11-12', '11-18'), ('11/20〜11/24 楽天ブラックフライデー', '11-20', '11-24'), ('11/25〜11/26 セールなし', '11-25', '11-26'), ('11/27〜11/30 Amazon ブラックフライデー', '11-27', '11-30'), ('12/1〜12/7 Amazon ブラックフライデー（12/4〜 楽天スーパーSALE も）', '12-01', '12-07'), ('12/8〜12/10 楽天スーパーSALE の終わり', '12-08', '12-10'),
       ('12/12〜12/16 セールなし（谷間）', '12-12', '12-16'), ('12/17〜12/21 Amazon クリスマスSale・Yahoo!・楽天大感謝祭', '12-17', '12-21')]
P(); P('■ ② モールの大型セールがある日・無い日（終日・Shopify の来訪と決済まで終えた来訪）')
agg = {}
for nm, a, z in PER:
    v = [sum(fd[d][j] for d in rng(a, z)) for j in range(4)]; agg[nm] = v
    P(f"  {nm}: 来訪 {v[0]:,}・カート {v[1]/v[0]:.2%}・決済画面からの完了 {v[3]/v[2]:.1%}・来た100人の注文 {v[3]/v[0]*100:.2f}件")
P(f"  今日（〜15:00）: 来訪 {sum(x[0] for x in hs.values())}・カート {sum(x[1] for x in hs.values())/sum(x[0] for x in hs.values()):.2%}・完了 {sum(x[3] for x in hs.values())}/{sum(x[2] for x in hs.values())}・来た100人の注文 {sum(ho.values())/sum(x[0] for x in hs.values())*100:.2f}件")
def z2(a, b):
    p = (a[1] + b[1]) / (a[0] + b[0]); return (b[1] / b[0] - a[1] / a[0]) / math.sqrt(p * (1 - p) * (1 / a[0] + 1 / b[0]))
SD = rng('11-20', '11-24') + rng('11-27', '12-10') + rng('12-17', '12-21'); ND = rng('11-12', '11-18') + rng('11-25', '11-26') + rng('12-12', '12-16')
sale = [sum(fd[d][j] for d in SD) for j in range(4)]; none = [sum(fd[d][j] for d in ND) for j in range(4)]
P(f"  セールのある {len(SD)}日: 来た100人の注文 {sale[3]/sale[0]*100:.2f}件（カート {sale[1]/sale[0]:.2%}）↔ 無い {len(ND)}日: {none[3]/none[0]*100:.2f}件（{none[1]/none[0]:.2%}）・比 ×{(sale[3]/sale[0])/(none[3]/none[0]):.2f}（z {z2((none[0], none[3]), (sale[0], sale[3])):+.1f}）")
g0, g1 = agg['12/12〜12/16 セールなし（谷間）'], agg['12/17〜12/21 Amazon クリスマスSale・Yahoo!・楽天大感謝祭']
P(f"  谷間 → いまのセール: 注文/来訪 ×{(g1[3]/g1[0])/(g0[3]/g0[0]):.2f}（z {z2((g0[0], g0[3]), (g1[0], g1[3])):+.1f}）・カート ×{(g1[1]/g1[0])/(g0[1]/g0[0]):.2f}（z {z2((g0[0], g0[1]), (g1[0], g1[1])):+.1f}）")
P('  （11/19・12/11 はセールが数時間だけなので、どちらにも入れていない）')
P('  いまのセールの間の日ごと: ' + '・'.join(f"{d[5:]} {fd[d][3]/fd[d][0]*100:.2f}件" for d in rng('12-17', '12-21')))
# ページの顔ぶれをそろえる
NM = {'washable-reusable': 'ナノガラス脱毛パッド', 'vacuum-adsorption-car': 'W固定スマホ車載ホルダー', 'portable-small-wireless': '4-in-1マルチクリーナー', 'high-end-nose': 'スマートノーズEMS美顔器', 'nano-fine-fiber': '伸縮ガラスクリーナー', 'soft-silicone-car': 'ワイド水切りワイパー'}
R2 = L(D + 'shop_page_day_1127_1222_raw.json'); PG = collections.defaultdict(lambda: collections.defaultdict(lambda: [0] * 4))
for k in ('dp', 'dp0'):
    for r in rows(R2, k):
        for j, x in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): PG[r['landing_page_path']][r['day']][j] += I(r[x])
def pa(p, ds): return [sum(PG[p].get(d, [0] * 4)[j] for d in ds) for j in range(4)]
A, Z = rng('12-01', '12-16'), rng('12-17', '12-22')
beauty = [p for p in PG if 'washable-reusable' in p or 'high-end-nose' in p]
P(); P('■ ページで分ける（商品ページに着いた来訪・全部の入口）')
for nm, a, z in (('12/01〜12/07 セール', '12-01', '12-07'), ('12/12〜12/16 谷間', '12-12', '12-16'), ('12/17〜12/22（途中）いまのセール', '12-17', '12-22')):
    ds = rng(a, z); bt = [sum(pa(p, ds)[j] for p in beauty) for j in range(4)]; ot = [sum(pa(p, ds)[j] for p in PG if p not in beauty) for j in range(4)]
    P(f"  {nm}: 美容の2ページ（ナノガラス脱毛パッド・スマートノーズEMS美顔器） 来訪 {bt[0]:,}・カート {bt[1]/bt[0]:.2%}・来た100人の購入 {bt[3]/bt[0]*100:.2f}件｜それ以外の全部のページ 来訪 {ot[0]:,}・カート {ot[1]/ot[0]:.2%}・{ot[3]/ot[0]*100:.2f}件")
V, S2 = rng('12-12', '12-16'), rng('12-17', '12-21')
for lab, ps in (('美容の2ページ', beauty), ('それ以外', [p for p in PG if p not in beauty])):
    a = [sum(pa(p, V)[j] for p in ps) for j in range(4)]; z = [sum(pa(p, S2)[j] for p in ps) for j in range(4)]
    P(f"  谷間 → いまのセール（12/17〜12/21）{lab}: 来た100人の購入 {a[3]/a[0]*100:.2f} → {z[3]/z[0]*100:.2f}件（×{(z[3]/z[0])/(a[3]/a[0]):.2f}・z {z2((a[0], a[3]), (z[0], z[3])):+.1f}）・カート {a[1]/a[0]:.2%} → {z[1]/z[0]:.2%}（z {z2((a[0], a[1]), (z[0], z[1])):+.1f}）")
P('  主なページごと（12/01〜12/16 → 12/17〜12/22 途中）')
for k, v in NM.items():
    ps = [p for p in PG if k in p]; a = [sum(pa(p, A)[j] for p in ps) for j in range(4)]; z = [sum(pa(p, Z)[j] for p in ps) for j in range(4)]
    P(f"    {v}: 来訪 {a[0]:,} → {z[0]:,}・カート {a[1]/a[0]:.1%} → {z[1]/z[0]:.1%}・来た100人の購入 {a[3]/a[0]*100:.2f} → {z[3]/z[0]*100:.2f}件（z {z2((a[0], a[3]), (z[0], z[3])):+.1f}）")
# ---- ④ 広告の届き先 ----
def meta(f):
    t = json.load(open(D + f))['data']['data'].splitlines(); hd = t[0][t[0].index('{') + 1:t[0].index('}')].split(',')
    return [dict(zip(hd, next(csv.reader(io.StringIO(l.strip()))))) for l in t[1:]]
F0 = lambda x: 0.0 if x in ('null', '', None) else float(x)
def shares(rs, key, ds):
    a = collections.defaultdict(lambda: [0.0] * 5)
    for r in rs:
        if r['date'] in ds:
            for j, k in enumerate(('cost', 'impressions', 'link_clicks', 'offsite_conversions_fb_pixel_add_to_cart', 'offsite_conversions_fb_pixel_purchase')): a[key(r)][j] += F0(r[k])
    return a
for title, f, key in (('配信面', 'meta_placement_1208_1222_raw.json', lambda r: r['publisher_platform'] + '/' + r['platform_position']), ('年代', 'meta_agegender_1201_1222_raw.json', lambda r: r['age'])):
    rs = meta(f); a = shares(rs, key, set(rng('12-15', '12-21'))); z = shares(rs, key, {T}); ta = [sum(v[j] for v in a.values()) for j in range(5)]; tz = [sum(v[j] for v in z.values()) for j in range(5)]
    P(); P(f'■ ④ {title}（12/15〜12/21 → 今日 途中）: 広告費の割合｜1人呼ぶ値段｜カート÷クリック（Meta）')
    for k in sorted(set(a) | set(z), key=lambda k: -a[k][0]):
        if a[k][0] / ta[0] < .02 and z[k][0] / tz[0] < .02: continue
        P(f"    {k}: {a[k][0]/ta[0]:.0%} → {z[k][0]/tz[0]:.0%}｜{a[k][0]/a[k][2] if a[k][2] else 0:.0f} → {z[k][0]/z[k][2] if z[k][2] else 0:.0f}円｜{a[k][3]/a[k][2] if a[k][2] else 0:.1%} → {z[k][3]/z[k][2] if z[k][2] else 0:.1%}（{int(z[k][3])}/{int(z[k][2])}）")
    ex = sum(z[k][2] * (a[k][3] / a[k][2] if a[k][2] else 0) for k in z)
    P(f"    合計 1人呼ぶ値段 {ta[0]/ta[2]:.0f} → {tz[0]/tz[2]:.0f}円・カート÷クリック {ta[3]/ta[2]:.1%} → {tz[3]/tz[2]:.1%}（いまの割合のまま12/15〜21の出方なら {ex:.1f} → 実際 {int(tz[3])}・この数以下 {le(int(tz[3]), ex):.1%}｜割合が変わった分は ×{ex/(tz[2]*ta[3]/ta[2]):.2f}）")
open(D + 'why15_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
