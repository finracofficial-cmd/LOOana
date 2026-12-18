# -*- coding: utf-8 -*-
"""12/18 18時台 ユーザー「なんでシェーバーはクリックする単価たかかったんや？？」
携帯電動シェーバー v3（12/17 19:48〜12/18 17:52）の 1人呼ぶ値段を「1,000回見せる値段」と「押す割合」に分け、
①同じ期間のほかの広告 ②同じ動画の v2 の広告A（11/14〜11/19）と比べる。相手（年代×性別・配置）の分と、同じ相手の中での差に分ける。
数字は保存した取得結果から読む（手で写さない）。12/18 は 18:04 の取得（ほかの広告は途中の数字）。"""
import json, collections, math
f = lambda v: float(v) if v not in ('null', '', None) else 0.0
def load(fn, kcols=(1, 2), first=3):
    rows = []
    for l in json.load(open(fn))['data']['data'].splitlines()[1:]:
        p = l.strip().split(',')
        rows.append((p[0], tuple(p[i] for i in kcols), f(p[first]), f(p[first + 1]), f(p[first + 2]), f(p[first + 3])))
    return rows
out = []; P = out.append
G = '携帯電動シェーバーv3'; CAT = 'カタログ全部（テスト）'
def pois_le(k, mu): return sum(math.exp(-mu) * mu ** i / math.factorial(i) for i in range(int(k) + 1))
S = lambda t, i: sum(v[i] for v in t.values())
def decomp(me, ot, label, other_name):
    mc, mi, mk, mv = (S(me, i) for i in range(4)); oc, oi, ok_, ovv = (S(ot, i) for i in range(4))
    cov = [k for k, v in me.items() if ot.get(k, [0, 0])[1] > 0 and v[1] > 0]; ci = sum(me[k][1] for k in cov)
    cpm_me, cpm_ot = mc / mi * 1000, oc / oi * 1000
    cpm_mix = sum(me[k][1] * ot[k][0] / ot[k][1] for k in cov) / ci * 1000
    ctr_me, ctr_ot = mk / mi, ok_ / oi
    ctr_mix = sum(me[k][1] * ot[k][2] / ot[k][1] for k in cov) / ci
    P(f"■ {label}（{G} ↔ {other_name}）")
    P(f"広告費 {mc:,.0f}・表示 {mi:,.0f}・クリック {mk:.0f}・1人呼ぶ値段 {mc/mk:,.0f}円｜{other_name} {oc/ok_:,.0f}円（×{(mc/mk)/(oc/ok_):.2f}）")
    P(f"見せる値段（1,000回）: {cpm_me:,.0f}円 ↔ {cpm_ot:,.0f}円（×{cpm_me/cpm_ot:.2f}）＝ 相手の分 ×{cpm_mix/cpm_ot:.2f} × 同じ相手の中 ×{cpm_me/cpm_mix:.2f}")
    P(f"押す割合: {ctr_me:.2%} ↔ {ctr_ot:.2%}（×{ctr_me/ctr_ot:.2f}）＝ 相手の分 ×{ctr_mix/ctr_ot:.2f} × 同じ相手の中 ×{ctr_me/ctr_mix:.2f}（同じ相手なら {ctr_mix:.2%}）")
    exp = ctr_mix * mi
    P(f"同じ相手に {other_name} 並みに押されていたらクリックは {exp:.1f} → 実際 {mk:.0f}（この数以下になる確率 {pois_le(mk, exp):.1%}）")
    P(f"1人呼ぶ値段の倍 ×{(mc/mk)/(oc/ok_):.2f} ＝ 見せる値段 ×{cpm_me/cpm_ot:.2f} ÷ 押す割合 ×{ctr_me/ctr_ot:.2f}")
    return cpm_mix, ctr_mix
def bucket(rows, pick):
    me = collections.defaultdict(lambda: [0, 0, 0, 0]); ot = collections.defaultdict(lambda: [0, 0, 0, 0]); ov = collections.defaultdict(lambda: [0, 0, 0, 0])
    for c, k, co, im, cl, vv in rows:
        if c == G: t = me
        elif pick(c):
            t = ot
            if c != CAT:
                for i, x in enumerate((co, im, cl, vv)): ov[k][i] += x
        else: continue
        for i, x in enumerate((co, im, cl, vv)): t[k][i] += x
    return me, ot, ov
# ① 同じ期間のほかの広告
AG = load('meta_agegender_1217_1218_1804_raw.json')
me, ot, ov = bucket(AG, lambda c: True)
decomp(me, ot, '年代×性別', '同じ期間のほかの広告')
mi = S(me, 1); mk = S(me, 2); mv = S(me, 3); mc = S(me, 0)
cv = [k for k in me if ov[k][1] > 0 and me[k][1] > 0]
v3_me = mv / mi; v3_mix = sum(me[k][1] * ov[k][3] / ov[k][1] for k in cv) / sum(me[k][1] for k in cv)
p_me = mk / mv; p_mix = sum(me[k][1] * ov[k][2] / ov[k][1] for k in cv) / sum(me[k][1] * ov[k][3] / ov[k][1] for k in cv)
P(f"動画: 3秒まで見た {v3_me:.1%}（同じ相手のほかの動画 {v3_mix:.1%}・×{v3_me/v3_mix:.2f}）｜見た人が押す {p_me:.1%}（同 {p_mix:.1%}・×{p_me/p_mix:.2f}）")
P(f"  押す割合 ×{(mk/mi)/((v3_mix)*(p_mix)):.2f}（同じ相手のほかの動画比）＝ 3秒まで見た ×{v3_me/v3_mix:.2f} × 見た人が押す ×{p_me/p_mix:.2f}")
P('  区分｜表示の割合（ほかの広告）｜見せる値段 v3 ↔ ほか｜押す割合 v3（クリック数）↔ ほか｜3秒まで見た v3 ↔ ほかの動画')
oi = S(ot, 1)
for k, v in sorted(me.items(), key=lambda x: -x[1][1])[:8]:
    if v[1] < 40: continue
    o = ot[k]; w = ov[k]
    P(f"  {k[0]} {k[1]}｜{v[1]/mi:.0%}（{o[1]/oi:.0%}）｜{v[0]/v[1]*1000:,.0f} ↔ {o[0]/o[1]*1000:,.0f}円｜{v[2]/v[1]:.2%}（{v[2]:.0f}）↔ {o[2]/o[1]:.2%}｜{v[3]/v[1]:.0%} ↔ {w[3]/w[1]:.0%}")
male = sum(v[1] for k, v in me.items() if k[1] == 'male') / mi; young = sum(v[1] for k, v in me.items() if k[0] in ('18-24', '25-34')) / mi
P(f"v3 の表示: 男性 {male:.0%}・18〜34歳 {young:.0%}（ほかの広告は 男性 {sum(v[1] for k, v in ot.items() if k[1]=='male')/oi:.0%}・18〜34歳 {sum(v[1] for k, v in ot.items() if k[0] in ('18-24','25-34'))/oi:.0%}）")
lo = mc / (mk + 2 * math.sqrt(mk)); hi = mc / (mk - 2 * math.sqrt(mk))
P(f"クリック {mk:.0f} のぶれ（±2σ）で見た1人呼ぶ値段の幅: {lo:,.0f}〜{hi:,.0f}円")
P('')
PL = load('meta_placement_1217_1218_1804_raw.json')
mep, otp, ovp = bucket(PL, lambda c: True)
decomp(mep, otp, '配置', '同じ期間のほかの広告')
mip = S(mep, 1); oip = S(otp, 1)
P('  配置｜表示の割合（ほかの広告）｜見せる値段 v3 ↔ ほか｜押す割合 v3（クリック数）↔ ほか｜3秒まで見た v3 ↔ ほかの動画')
for k, v in sorted(mep.items(), key=lambda x: -x[1][1])[:6]:
    if v[1] < 40: continue
    o = otp[k]; w = ovp[k]
    P(f"  {k[0]} {k[1]}｜{v[1]/mip:.0%}（{o[1]/oip:.0%}）｜{v[0]/v[1]*1000:,.0f} ↔ {o[0]/o[1]*1000:,.0f}円｜{v[2]/v[1]:.2%}（{v[2]:.0f}）↔ {o[2]/o[1]:.2%}｜{v[3]/v[1]:.0%} ↔ {(w[3]/w[1] if w[1] else 0):.0%}")
P('')
# ② 同じ動画の v2 の広告A（11/14〜11/19）
V2 = load('meta_shaver_v2_agegender_1114_1119_raw.json', kcols=(2, 3), first=4)
raw = [l.strip().split(',') for l in json.load(open('meta_shaver_v2_agegender_1114_1119_raw.json'))['data']['data'].splitlines()[1:]]
a = collections.defaultdict(lambda: [0, 0, 0, 0]); b = collections.defaultdict(lambda: [0, 0, 0, 0])
for p in raw:
    t = a if p[1] == 'A' else b
    for i in range(4): t[(p[2], p[3])][i] += f(p[4 + i])
decomp(me, a, '同じ動画の前回', 'v2 の広告A（11/14〜11/19・同じ動画 0622.mp4）')
ac, ai, ak, av = (S(a, i) for i in range(4))
P(f"動画: 3秒まで見た v3 {mv/mi:.1%} ↔ v2A {av/ai:.1%}（×{(mv/mi)/(av/ai):.2f}）｜見た人が押す v3 {mk/mv:.1%} ↔ v2A {ak/av:.1%}（×{(mk/mv)/(ak/av):.2f}）")
P('  区分｜表示の割合 v3（v2A）｜見せる値段 v3 ↔ v2A｜押す割合 v3（クリック数）↔ v2A')
for k, v in sorted(me.items(), key=lambda x: -x[1][1])[:8]:
    if v[1] < 40 or a[k][1] == 0: continue
    o = a[k]
    P(f"  {k[0]} {k[1]}｜{v[1]/mi:.0%}（{o[1]/ai:.0%}）｜{v[0]/v[1]*1000:,.0f} ↔ {o[0]/o[1]*1000:,.0f}円｜{v[2]/v[1]:.2%}（{v[2]:.0f}）↔ {o[2]/o[1]:.2%}")
old3 = sum(v[1] for k, v in me.items() if k[0] in ('45-54', '55-64', '65+')) / mi; old2 = sum(v[1] for k, v in a.items() if k[0] in ('45-54', '55-64', '65+')) / ai
P(f"45歳以上の表示の割合: v3 {old3:.0%}・v2A {old2:.0%}／18〜34歳: v3 {young:.0%}・v2A {sum(v[1] for k, v in a.items() if k[0] in ('18-24','25-34'))/ai:.0%}")
# 年配（45歳以上）のクリック: v2A の割合なら v3 で何クリックか
P('')
P('■ キャンペーンごと（12/17〜12/18 18:04・表示 300 以上）: 見せる値段｜押す割合｜1人呼ぶ値段｜3秒まで見た｜見た人が押す｜18〜34歳の表示｜男性の表示')
camp = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
for c, k, co, im, cl, vv in AG:
    x = camp[c]; x[0] += co; x[1] += im; x[2] += cl; x[3] += vv
    if k[0] in ('18-24', '25-34'): x[4] += im
    if k[1] == 'male': x[5] += im
for c, v in sorted(camp.items(), key=lambda x: -(x[1][0] / x[1][2] if x[1][2] else 0)):
    if v[1] < 300: continue
    P(f"  {c}｜{v[0]/v[1]*1000:,.0f}円｜{v[2]/v[1]:.2%}｜{(v[0]/v[2] if v[2] else 0):,.0f}円｜{v[3]/v[1]:.1%}｜{(v[2]/v[3] if v[3] else 0):.1%}｜{v[4]/v[1]:.0%}｜{v[5]/v[1]:.0%}")
open('shaver_cpc_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
