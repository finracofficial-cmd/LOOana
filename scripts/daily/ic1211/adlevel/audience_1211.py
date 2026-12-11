# -*- coding: utf-8 -*-
"""12/11 17時台 広告単位の分析の続き: ⑦ 届いた相手（年代×性別・配置）が変わったか ⑧ 予算を動かした広告と動かしていない広告 ⑨ 落ち方は広告ごとの差か（ばらつきの検定）
⑩ 広告から来た人の流れを日ごとに（窓ごとの揺れ）⑪ 印なしの注文を日ごとに"""
import io, contextlib, csv, json, math, collections, random, os
HERE = '/home/user/LOOana/scripts/daily/ic1211/adlevel/'
ns = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open(HERE + 'adlevel_1211.py').read(), ns)
os.chdir(HERE)
label, SB, SA, ST_, SP, rows, INFO, B, A, T, M, U, UNT = (ns[k] for k in ('label', 'SB', 'SA', 'ST_', 'SP', 'rows', 'INFO', 'B', 'A', 'T', 'M', 'U', 'UNT'))
pois_le, pct = ns['pois_le'], ns['pct']
out = []
def P(s=''): out.append(s)
def load(fn):
    d = json.load(open(fn)); cols = d['requested_field_ids']; o = []
    for l in d['data'].splitlines()[1:]:
        p = next(csv.reader([l.strip()])); r = dict(zip(cols, p))
        for k in cols[3:]: r[k] = 0 if r[k] in ('null', '') else float(r[k])
        o.append(r)
    return o
AG0, AG1 = load('meta_ad_age_gender_1127_1207_raw.json'), load('meta_ad_age_gender_1208_1211_raw.json')
PL0, PL1 = load('meta_ad_placement_1127_1207_raw.json'), load('meta_ad_placement_1208_1211_raw.json')
def seg(rs, keyf):
    o = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0, 0]))
    for r in rs:
        x = o[r['ad_id']][keyf(r)]
        for i, k in enumerate(('cost', 'impressions', 'link_clicks', 'offsite_conversions_fb_pixel_add_to_cart', 'offsite_conversions_fb_pixel_purchase')): x[i] += r[k]
    return o
order = [r[1] for r in rows]
P('⑦ 届いた相手が変わったか（前 11/27〜12/07 → 後 12/08〜12/11 17時・Meta の数字・クリックの割合）')
P('   広告｜45歳以上 前 → 後｜男性 前 → 後｜顔ぶれの分（年代×性別）｜Instagram リール 前 → 後｜Facebook 前 → 後｜顔ぶれの分（配置）｜Meta の購入÷クリック 前 → 後（同じ顔ぶれの中の変化）')
def mix(a, S0, S1, K=60):
    s0, s1 = S0.get(a, {}), S1.get(a, {})
    c0 = sum(v[2] for v in s0.values()); c1 = sum(v[2] for v in s1.values()); p0 = sum(v[4] for v in s0.values())
    if not c0 or not c1 or not p0: return None
    r0 = p0 / c0
    rate = {k: (v[4] + K * r0) / (v[2] + K) for k, v in s0.items()}    # 区分ごとの買う割合（少ない区分は広告の平均へ寄せる）
    e1 = sum(v[2] * rate.get(k, r0) for k, v in s1.items()) / c1; e0 = sum(v[2] * rate[k] for k, v in s0.items()) / c0
    return e1 / e0
A0, A1 = seg(AG0, lambda r: (r['age'], r['gender'])), seg(AG1, lambda r: (r['age'], r['gender']))
Q0, Q1 = seg(PL0, lambda r: (r['publisher_platform'], r['platform_position'])), seg(PL1, lambda r: (r['publisher_platform'], r['platform_position']))
def share(S, a, f):
    s = S.get(a, {}); c = sum(v[2] for v in s.values())
    return sum(v[2] for k, v in s.items() if f(k)) / c * 100 if c else 0
old = lambda k: k[0] in ('45-54', '55-64', '65+'); male = lambda k: k[1] == 'male'
reel = lambda k: k == ('instagram', 'instagram_reels'); fb = lambda k: k[0] == 'facebook'
MIXA, MIXP = {}, {}
for a in order + [x for x in ('52591064841012',) if x not in order]:
    ma, mp_ = mix(a, A0, A1), mix(a, Q0, Q1); MIXA[a], MIXP[a] = ma, mp_
    c0 = sum(v[2] for v in A0.get(a, {}).values()); c1 = sum(v[2] for v in A1.get(a, {}).values())
    p0 = sum(v[4] for v in A0.get(a, {}).values()); p1 = sum(v[4] for v in A1.get(a, {}).values())
    if not c0 or not c1: continue
    r0, r1 = p0 / c0 * 100, p1 / c1 * 100
    within = (r1 / r0) / ma if ma and r0 else 0
    P(f"  {label(a)}｜{share(A0, a, old):.0f}% → {share(A1, a, old):.0f}%｜{share(A0, a, male):.0f}% → {share(A1, a, male):.0f}%｜×{ma:.2f}｜{share(Q0, a, reel):.0f}% → {share(Q1, a, reel):.0f}%｜{share(Q0, a, fb):.0f}% → {share(Q1, a, fb):.0f}%｜×{mp_:.2f}｜{r0:.2f}% → {r1:.2f}%（×{within:.2f}）")
va = [MIXA[a] for a in order if MIXA.get(a)]; vp = [MIXP[a] for a in order if MIXP.get(a)]
P(f'   顔ぶれの分の幅（{len(va)}本）: 年代×性別 ×{min(va):.2f}〜×{max(va):.2f}／配置 ×{min(vp):.2f}〜×{max(vp):.2f}（1.00 ＝ 相手の割合が変わっても買う割合の見込みは同じ）')
P('   ※ 顔ぶれの分 ＝ 前の区分ごとの買う割合（Meta 計上・少ない区分は広告の平均へ寄せた）を、後のクリックの割合に当てた見込み ÷ 前')
# ---- ⑧ 予算を動かした広告
P()
P('⑧ 12/08〜12/10 に予算を動かした広告セットと、動かしていない広告セット（1日あたりの利益・印つき・前 → 後）')
CH = {'伸縮ガラスクリーナー': '3回（12/08 上げ・12/08 夜 下げ・12/10 下げ）', '伸縮ガラスクリーナー sabu': '3回（12/08 上げ・12/08 夜 下げ・12/10 下げ）', 'ナノガラス脱毛パッド２': '2回（12/08 上げ・12/10 下げ）',
      '4-in-1マルチクリーナー': '2回（12/09 上げ・12/10 下げ）', '快適マジックインソール v3': '1回（12/08 下げ）', 'ワイド水切りワイパー': '1回（12/08 下げ）', 'ナノガラス爪やすり': '1回（12/08 下げ）',
      'W固定スマホ車載ホルダー': '1回（12/09 上げ）', 'W固定スマホ車載ホルダー -sab': '1回（12/09 上げ）', '2WAY防眩サンバイザー': '1回（12/09 下げ）'}
G = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0, []])
for d, a, pb, pa, parts, exp, pr, pos, nrb in rows:
    s = INFO[a][1]; n = CH.get(s, '0回')
    g = 'A 上げたあと下げた（2〜3回）' if n[0] in '23' else ('B 1回上げた' if '上げ' in n else ('C 1回下げた' if '下げ' in n else 'D 動かしていない'))
    x = G[g]; x[0] += pb; x[1] += pa; x[2] += SB[a]['o']; x[3] += SA[a]['o']; x[4] += exp; x[5] += SA[a]['clk'] * SP[a]['cvr'] / 100 if SP[a]['clk'] else SA[a]['clk'] * SB[a]['cvr'] / 100; x[6].append(label(a))
for g in sorted(G):
    x = G[g]
    P(f"  {g}: 利益/日 {x[0]:+,.0f} → {x[1]:+,.0f}（{x[1] - x[0]:+,.0f}）｜後の注文 {x[3]}件（前の買われ方なら {x[4]:.1f}件・この数以下 {pct(pois_le(x[3], x[4]))}／その前 11/13〜26 の買われ方なら {x[5]:.1f}件・{pct(pois_le(x[3], x[5]))}）")
    P(f"       {'・'.join(x[6])}")
P('   ※ 上げるのは直前が良かった広告（上げた日の前が「前」の窓に入る）なので、上げたあと下がる向きに出やすい。上げたせいとは言えない（答え合わせ2回と同じ注意）')
# 上げる直前の4日（12/04〜07）と、その前（11/27〜12/03）
P('   上げた4つの広告の倍率: 11/13〜26｜11/27〜12/03｜12/04〜07（上げる直前）｜12/08〜10')
st, R_B, R_A, R_PRE = ns['st'], ns['R_B'], ns['R_A'], ns['R_PRE']
for a in order:
    if CH.get(INFO[a][1], '0')[0] in '23':
        x1 = st(a, ns['span']('2026-11-27', '2026-12-03'), R_B); x2 = st(a, ns['span']('2026-12-04', '2026-12-07'), R_B)
        P(f"     {label(a)}: {SP[a]['bai']:.2f}｜{x1['bai']:.2f}（{x1['o']}件）｜{x2['bai']:.2f}（{x2['o']}件）｜{SA[a]['bai']:.2f}（{SA[a]['o']}件）")
# ---- ⑨ ばらつき
P()
P('⑨ 落ちた広告と上がった広告の差は、偶然のばらつきを超えているか（来た人の買う割合・前 → 後）')
ads = [a for a in order if SB[a]['o'] > 0]
tot0c, tot0o = sum(SB[a]['clk'] for a in ads), sum(SB[a]['o'] for a in ads); tot1c, tot1o = sum(SA[a]['clk'] for a in ads), sum(SA[a]['o'] for a in ads)
r = (tot1o / tot1c) / (tot0o / tot0c)
def chi(o0, o1):
    s = 0
    for a in ads:
        e = SA[a]['clk'] * (o0[a] / SB[a]['clk']) * r_
        if e > 0: s += (o1[a] - e) ** 2 / e
    return s
r_ = r; obs = chi({a: SB[a]['o'] for a in ads}, {a: SA[a]['o'] for a in ads})
random.seed(1211); N = 4000; ge = 0
def rpois(lam):
    L = math.exp(-lam); k = 0; p = 1.0
    while True:
        p *= random.random()
        if p <= L: return k
        k += 1
for _ in range(N):
    o0 = {a: max(1, rpois(SB[a]['o'])) for a in ads}; o1 = {a: rpois(SA[a]['clk'] * SB[a]['o'] / SB[a]['clk'] * r) for a in ads}
    t1 = sum(o1.values()); t0 = sum(o0.values()); r_ = (t1 / tot1c) / (t0 / tot0c)
    if chi(o0, o1) >= obs: ge += 1
P(f'   {len(ads)}本まとめて: 後の買う割合 ÷ 前 ＝ ×{r:.2f}（注文 {tot1o}件・前の買われ方なら {tot1c * tot0o / tot0c:.1f}件・この数以下 {pct(pois_le(tot1o, tot1c * tot0o / tot0c))}）')
P(f'   広告ごとのばらつき: 全部の広告が同じ ×{r:.2f} で動いたと置いて {N}回 作り直すと、今と同じかそれ以上にばらつく割合は {ge / N * 100:.0f}% ＝ {"偶然の範囲内" if ge / N > 0.1 else ("偶然でも起きるが端" if ge / N > 0.02 else "偶然では起きにくい")}')
# ---- ⑩ 日ごとの流れ
P()
P('⑩ 広告から来た人（utm_medium=paid）の流れを日ごとに: カートに入れる割合｜決済画面からの完了｜来訪あたり購入')
D = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
for rr in json.load(open('shop_sess_medium_day_1113_1211_raw.json'))['rows']:
    k = 'paid' if rr['utm_medium'] == 'paid' else ('none' if rr['utm_medium'] is None else 'other'); x = D[k][rr['day'][:10]]
    for i, c in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): x[i] += int(rr[c])
days = sorted(D['paid'])
def w(k, ds): return [sum(D[k][d][i] for d in ds) for i in range(4)]
def line(nm, k, ds):
    x = w(k, ds); return f"   {nm}: 来訪/日 {x[0] / len(ds):,.0f}・カート {x[1] / x[0] * 100:.2f}%・完了 {x[3] / x[2] * 100:.1f}%・来訪あたり購入 {x[3] / x[0] * 100:.2f}%"
for nm, a_, b_ in (('11/13〜11/26', '2026-11-13', '2026-11-26'), ('11/27〜12/07', '2026-11-27', '2026-12-07'), ('12/08〜12/10', '2026-12-08', '2026-12-10'), ('12/11（途中）', T, T)):
    P(line(nm, 'paid', [d for d in days if a_ <= d <= b_]))
base = [d for d in days if d <= '2026-12-07']
def rollv(k, i, j, n=3): return sorted(w(k, base[s:s + n])[i] / w(k, base[s:s + n])[j] * 100 for s in range(len(base) - n + 1))
for nm, i, j in (('カートに入れる割合', 1, 0), ('決済画面からの完了', 3, 2), ('来訪あたり購入', 3, 0)):
    v = rollv('paid', i, j); x = w('paid', A); cur = x[i] / x[j] * 100
    P(f"   3日の窓（11/13〜12/07 の {len(v)}個）の {nm}: {v[0]:.2f}〜{v[-1]:.2f}%（真ん中 {v[len(v) // 2]:.2f}%）→ 12/08〜10 は {cur:.2f}%＝下から {sum(1 for y in v if y < cur) + 1}番目")
P('   日ごと（12/04〜）: ' + '｜'.join(f"{d[5:]} カート {D['paid'][d][1] / D['paid'][d][0] * 100:.1f}%・購入 {D['paid'][d][3] / D['paid'][d][0] * 100:.2f}%" for d in days if d >= '2026-12-04'))
# ---- ⑪ 印なし
P()
P('⑪ 広告の印が無い来訪（参照元なし・検索・再訪など）と、印なしの注文を日ごとに')
for nm, a_, b_ in (('11/13〜11/26', '2026-11-13', '2026-11-26'), ('11/27〜12/07', '2026-11-27', '2026-12-07'), ('12/08〜12/10', '2026-12-08', '2026-12-10'), ('12/11（途中）', T, T)):
    ds = [d for d in days if a_ <= d <= b_]; x = w('none', ds); uo = sum(UNT[d][0] for d in ds); us = sum(UNT[d][1] for d in ds)
    P(f"   {nm}: 来訪/日 {x[0] / len(ds):,.0f}・カート {x[1] / x[0] * 100:.1f}%・来訪あたり購入 {x[3] / x[0] * 100:.2f}%（購入 {x[3] / len(ds):.1f}件/日）｜印なしの注文 {uo / len(ds):.1f}件/日・売上 {us / len(ds):,.0f}円/日")
e = 91 / 11 * 3; o = sum(UNT[d][0] for d in A)
v = sorted(sum(UNT[d][0] for d in base[s:s + 3]) for s in range(len(base) - 2))
P(f"   印なしの注文 12/08〜10: {o}件（11/27〜12/07 の割合なら {sum(UNT[d][0] for d in B) / len(B) * 3:.1f}件・この数以下 {pct(pois_le(o, sum(UNT[d][0] for d in B) / len(B) * 3))}）／3日の窓 {len(v)}個は {v[0]}〜{v[-1]}件（真ん中 {v[len(v) // 2]}件）＝下から {sum(1 for y in v if y < o) + 1}番目")
P('   日ごとの印なしの注文（12/04〜）: ' + '｜'.join(f"{d[5:]} {UNT[d][0]}件・{UNT[d][1]:,.0f}円" for d in days if d >= '2026-12-04'))
open('audience_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
