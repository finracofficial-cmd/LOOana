# -*- coding: utf-8 -*-
"""12/04 ユーザー「売る商品が男性向けが増えたからクリック率低下した説ある？商品の違いが大きいかな？」
① 同じキャンペーン（＝同じ商品・同じ広告）の中で、男性と女性・45歳以上と44歳以下でクリック率がどれだけ違うか
② キャンペーンごとの「男性の割合」「45歳以上の割合」とクリック率・CPM・クリック1回
③ 相手をそろえたクリック率（どのキャンペーンも、店全体と同じ顔ぶれの 12区分に見せたとしたら）＝商品・広告そのものの押されやすさ
④ 夏の売れ筋 ↔ いまの商品 を、そのままのクリック率と、相手をそろえたクリック率で比べる
⑤ 月ごと（アカウント全体）: 顔ぶれが変わった分 ↔ 同じ区分の中で変わった分
入力: camp_agegender_0301_1203_raw.json（Meta・3/1〜12/03・キャンペーン×年代×性別の合計。広告の古さは混ざる）・../cpc/month_agegender_raw.json"""
import json, re, collections, statistics as st
R = '/home/user/LOOana/'; W = R + 'scripts/daily/ic1204/gender/'
z = lambda x: 0.0 if x in ('null', '') else float(x)
def table(f):
    s = json.load(open(f))['data']['data'].split('\n'); n0 = int(re.match(r'\[(\d+)\]', s[0]).group(1)); rows = [l.strip() for l in s[1:] if l.strip()]; assert len(rows) == n0; return rows
AGES = ('18-24', '25-34', '35-44', '45-54', '55-64', '65+'); K12 = [(a, g) for a in AGES for g in ('female', 'male')]
C = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0])); allc = 0.0
for l in table(W + 'camp_agegender_0301_1203_raw.json'):
    head, c, i, k = l.rsplit(',', 3); camp, age, g = head.rsplit(',', 2); allc += z(c)
    if g in ('female', 'male') and age in AGES: v = C[camp][(age, g)]; v[0] += z(c); v[1] += z(i); v[2] += z(k)
out = []
def P(x=''): print(x); out.append(x)
def S(camp, keys):
    t = [0.0, 0.0, 0.0]
    for k in keys:
        v = C[camp].get(k)
        if v: t[0] += v[0]; t[1] += v[1]; t[2] += v[2]
    return t
F45 = [(a, 'female') for a in AGES[3:]]; M45 = [(a, 'male') for a in AGES[3:]]; F44 = [(a, 'female') for a in AGES[:3]]; M44 = [(a, 'male') for a in AGES[:3]]
TOT = {k: [sum(C[c].get(k, [0, 0, 0])[j] for c in C) for j in range(3)] for k in K12}; TI = sum(v[1] for v in TOT.values())
P(f"■ 3/1〜12/03 の合計: 広告費 {allc:,.0f}円・{len(C)}キャンペーン")
P('  店全体の 4区分（表示の割合｜クリック率｜CPM｜クリック1回）: ' + ' ／ '.join(f"{lab} {sum(TOT[k][1] for k in ks)/TI:.0%}｜{sum(TOT[k][2] for k in ks)/sum(TOT[k][1] for k in ks):.2%}｜{sum(TOT[k][0] for k in ks)/sum(TOT[k][1] for k in ks)*1000:,.0f}｜{sum(TOT[k][0] for k in ks)/sum(TOT[k][2] for k in ks):.0f}円" for lab, ks in (('女性18〜44', F44), ('女性45以上', F45), ('男性18〜44', M44), ('男性45以上', M45))))
# ---- ① 同じキャンペーンの中の差 ----
P()
P('■ ① 同じキャンペーンの中で（＝同じ商品・同じ広告を見せて）: 男性 ÷ 女性・45歳以上 ÷ 44歳以下。それぞれ 2万表示・100クリック以上あるキャンペーンだけ')
def gap(la, A_, lb, B_):
    rows = []
    for c in C:
        a, b = S(c, A_), S(c, B_)
        if min(a[1], b[1]) < 20000 or min(a[2], b[2]) < 100: continue
        rows.append(((a[2] / a[1]) / (b[2] / b[1]), (a[0] / a[1]) / (b[0] / b[1]), (a[0] / a[2]) / (b[0] / b[2]), a[1] + b[1], c))
    w = sum(r[3] for r in rows)
    P(f"  {la} ÷ {lb}（{len(rows)}本）: クリック率 中央値 ×{st.median(r[0] for r in rows):.2f}（{la}のほうが低い {sum(1 for r in rows if r[0] < 1)}本）・CPM ×{st.median(r[1] for r in rows):.2f}・クリック1回 ×{st.median(r[2] for r in rows):.2f}（{la}のほうが高い {sum(1 for r in rows if r[2] > 1)}本）")
gap('男性45以上', M45, '女性45以上', F45); gap('男性18〜44', M44, '女性18〜44', F44); gap('女性45以上', F45, '女性18〜44', F44); gap('男性45以上', M45, '男性18〜44', M44); gap('男性', M44 + M45, '女性', F44 + F45)
# ---- ②③ キャンペーンごと ----
STD = {k: TOT[k][1] / TI for k in K12}
def std_ctr(c):
    cov = sum(STD[k] for k in K12 if C[c].get(k, [0, 0, 0])[1] >= 300)
    if cov < 0.85: return None
    return sum(STD[k] * C[c][k][2] / C[c][k][1] for k in K12 if C[c].get(k, [0, 0, 0])[1] >= 300) / cov
info = {}
for c in C:
    t = S(c, K12)
    if t[1] < 50000 or t[2] < 300: continue
    info[c] = dict(cost=t[0], imp=t[1], ctr=t[2] / t[1], cpm=t[0] / t[1] * 1000, cpc=t[0] / t[2], male=S(c, M44 + M45)[1] / t[1], old=S(c, F45 + M45)[1] / t[1], std=std_ctr(c))
P()
P('■ ②③ キャンペーンごと（広告費の多い順・上位28）: 男性の割合｜45歳以上の割合｜クリック率 → 相手を店全体の顔ぶれにそろえたクリック率｜CPM｜クリック1回')
for c, v in sorted(info.items(), key=lambda kv: -kv[1]['cost'])[:28]:
    P(f"  {c}（{v['cost']/10000:,.0f}万円）: 男性 {v['male']:.0%}｜45以上 {v['old']:.0%}｜{v['ctr']:.2%} → " + (f"{v['std']:.2%}" if v['std'] else '—') + f"｜{v['cpm']:,.0f}｜{v['cpc']:.0f}円")
def cls(v): return '男性が6割以上' if v['male'] >= 0.6 else ('女性が6割以上' if v['male'] <= 0.4 else 'どちらも4〜6割')
P('  男女の割合で分けると（広告費で足した合計）:')
for k in ('女性が6割以上', 'どちらも4〜6割', '男性が6割以上'):
    cs = [c for c, v in info.items() if cls(v) == k]; t = [sum(S(c, K12)[j] for c in cs) for j in range(3)]
    sv = [info[c]['std'] for c in cs if info[c]['std']]; sw = [info[c]['imp'] for c in cs if info[c]['std']]
    P(f"    {k}（{len(cs)}本・広告費 {t[0]/10000:,.0f}万円）: クリック率 {t[2]/t[1]:.2%}・相手をそろえると {sum(a*b for a, b in zip(sv, sw))/sum(sw):.2%}・CPM {t[0]/t[1]*1000:,.0f}・クリック1回 {t[0]/t[2]:.0f}円")
xs = [(v['male'], v['ctr'], v['std'], v['imp']) for v in info.values() if v['std']]
def wcorr(a, b, w):
    mw = sum(w); ma = sum(x * y for x, y in zip(a, w)) / mw; mb = sum(x * y for x, y in zip(b, w)) / mw
    cov = sum(wi * (x - ma) * (y - mb) for x, y, wi in zip(a, b, w)); va = sum(wi * (x - ma) ** 2 for x, wi in zip(a, w)); vb = sum(wi * (y - mb) ** 2 for y, wi in zip(b, w)); return cov / (va * vb) ** 0.5
P(f"  男性の割合とクリック率の関係（{len(xs)}本・表示の数で重み）: そのままのクリック率 相関 {wcorr([x[0] for x in xs], [x[1] for x in xs], [x[3] for x in xs]):+.2f}・相手をそろえたクリック率 相関 {wcorr([x[0] for x in xs], [x[2] for x in xs], [x[3] for x in xs]):+.2f}")
sd = sorted(v['std'] for v in info.values() if v['std']); q = lambda p: sd[int(p * (len(sd) - 1))]
P(f"  相手をそろえたクリック率の、キャンペーンによる開き: 下から1割 {q(.1):.2%}・真ん中 {q(.5):.2%}・上から1割 {q(.9):.2%}（{q(.9)/q(.1):.1f}倍）")
# ---- ④ 夏の売れ筋 ↔ いまの商品 ----
P()
P('■ ④ 夏の売れ筋 ↔ いま配信中の商品（キャンペーンの名前で拾う・3/1〜12/03 の合計）')
def pick(words): return [c for c in C if any(w in c for w in words)]
SUMMER = pick(('4WAY', '日傘', '害虫', '卓上冷感', 'UVパーカー', '腰掛けファン', 'ポンチョ'))
NOW = [c for c in ('伸縮ガラスクリーナー', 'ワイド水切りワイパー', 'W固定スマホ車載ホルダー', '2WAY防眩サンバイザー', 'クリアビューレインガードフィルムv2', '360°マルチクリップ車載スマホホルダー', '4-in-1マルチクリーナー', 'スマートノーズEMS美顔器v2', '快適マジックインソール v3', 'ナノガラス爪やすり', 'ワイパーリフレッシュツール') if c in C]
for lab, cs in (('夏の売れ筋', SUMMER), ('いまの商品（ナノガラス脱毛パッドを除く）', NOW), ('ナノガラス脱毛パッド', ['ナノガラス脱毛パッド'])):
    t = [sum(S(c, K12)[j] for c in cs) for j in range(3)]; m = sum(S(c, M44 + M45)[1] for c in cs) / t[1]; o = sum(S(c, F45 + M45)[1] for c in cs) / t[1]
    cell = {k: [sum(C[c].get(k, [0, 0, 0])[j] for c in cs) for j in range(3)] for k in K12}
    sc = sum(STD[k] * cell[k][2] / cell[k][1] for k in K12 if cell[k][1] > 0) / sum(STD[k] for k in K12 if cell[k][1] > 0)
    P(f"  {lab}（{len(cs)}本・広告費 {t[0]/10000:,.0f}万円）: 男性 {m:.0%}・45以上 {o:.0%}｜クリック率 {t[2]/t[1]:.2%} → 相手をそろえると {sc:.2%}｜CPM {t[0]/t[1]*1000:,.0f}・クリック1回 {t[0]/t[2]:.0f}円")
    P('      4区分のクリック率: ' + '・'.join(f"{l2} {sum(cell[k][2] for k in ks)/max(1,sum(cell[k][1] for k in ks)):.2%}（表示 {sum(cell[k][1] for k in ks)/t[1]:.0%}・クリック1回 {sum(cell[k][0] for k in ks)/max(1,sum(cell[k][2] for k in ks)):.0f}円）" for l2, ks in (('女性18〜44', F44), ('女性45以上', F45), ('男性18〜44', M44), ('男性45以上', M45))))
P('  夏の売れ筋に入れたキャンペーン: ' + '・'.join(SUMMER))
# ---- ⑤ 月ごと ----
P()
P('■ ⑤ アカウント全体のクリック率（月ごと・12区分）: その月 ÷ 比べる月 ＝ 顔ぶれが変わった分 × 同じ区分の中で変わった分')
MG = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0]))
for l in table(R + 'scripts/daily/ic1204/cpc/month_agegender_raw.json'):
    ym, age, g, c, i, k, pu = l.split(',')
    if g in ('female', 'male') and age in AGES: v = MG[ym.replace('|', '-')][(age, g)]; v[0] += z(c); v[1] += z(i); v[2] += z(k)
def dec(a, b):
    A_, B_ = MG[a], MG[b]; ia = sum(A_[k][1] for k in K12); ib = sum(B_[k][1] for k in K12); ca = sum(A_[k][2] for k in K12) / ia; cb = sum(B_[k][2] for k in K12) / ib
    mix = sum((B_[k][1] / ib) * (A_[k][2] / A_[k][1]) for k in K12) / ca
    return ca, cb, mix, cb / ca / mix
for a, b in (('2026-05', '2026-11'), ('2026-06', '2026-11'), ('2026-07', '2026-11'), ('2026-08', '2026-11'), ('2026-09', '2026-11'), ('2026-10', '2026-11'), ('2026-07', '2026-12'), ('2026-09', '2026-12')):
    ca, cb, mix, wi = dec(a, b); P(f"  {a[5:]}月 → {b[5:]}月: クリック率 {ca:.2%} → {cb:.2%}（×{cb/ca:.2f}）＝ 顔ぶれの分 ×{mix:.2f} × 同じ区分の中 ×{wi:.2f}")
P('  男性の割合（表示）: ' + '・'.join(f"{m[5:]}月 {sum(MG[m][k][1] for k in K12 if k[1]=='male')/sum(MG[m][k][1] for k in K12):.0%}" for m in sorted(MG) if m >= '2026-04'))
P('  45歳以上の割合（表示）: ' + '・'.join(f"{m[5:]}月 {sum(MG[m][k][1] for k in K12 if k[0] in AGES[3:])/sum(MG[m][k][1] for k in K12):.0%}" for m in sorted(MG) if m >= '2026-04'))
open(W + 'gender_1204.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
