# -*- coding: utf-8 -*-
"""12/17 10:3x ユーザー「グローブはなんでよぶねだんたかいの」
静電気ペット毛取りグローブの 1人呼ぶ値段を「1,000回見せる値段」と「押す割合」に分け、それぞれを
「届いた相手（年代×性別・配置）の分」と「同じ相手の中での差」に分ける。12/16〜12/17 10:27（途中の数字）。
数字は保存した取得結果から読む（手で写さない）。"""
import json, collections, math
f = lambda v: float(v) if v not in ('null', '', None) else 0.0
def load(fn):
    rows = []
    for l in json.load(open(fn))['data']['data'].splitlines()[1:]:
        p = l.strip().split(',')
        rows.append((p[0], (p[1], p[2]), f(p[3]), f(p[4]), f(p[5]), f(p[6])))
    return rows
out = []; P = out.append
G = '静電気ペット毛取りグローブ'; CAT = 'カタログ全部（テスト）'
CAR = ('2WAY防眩サンバイザー', '高見えレザードアポケットv2', 'クリアビューレインガードフィルムv2', 'ワイド水切りワイパー')
def pois_le(k, mu):
    return sum(math.exp(-mu) * mu ** i / math.factorial(i) for i in range(int(k) + 1))
def split(fn, label):
    rows = load(fn)
    me = collections.defaultdict(lambda: [0, 0, 0, 0]); ot = collections.defaultdict(lambda: [0, 0, 0, 0]); ov = collections.defaultdict(lambda: [0, 0, 0, 0])
    for c, k, co, im, cl, vv in rows:
        if c == G: t = me
        else:
            t = ot
            if c != CAT:  # 動画の数字はカタログ（動画ではない）を除く
                ov[k][0] += co; ov[k][1] += im; ov[k][2] += cl; ov[k][3] += vv
        t[k][0] += co; t[k][1] += im; t[k][2] += cl; t[k][3] += vv
    S = lambda t, i: sum(v[i] for v in t.values())
    mc, mi, mk, mv = (S(me, i) for i in range(4)); oc, oi, ok_, _ = (S(ot, i) for i in range(4))
    cov = [k for k, v in me.items() if ot[k][1] > 0 and v[1] > 0]
    ci = sum(me[k][1] for k in cov)
    cpm_me = mc / mi * 1000; cpm_ot = oc / oi * 1000
    cpm_mix = sum(me[k][1] * ot[k][0] / ot[k][1] for k in cov) / ci * 1000
    ctr_me = mk / mi; ctr_ot = ok_ / oi
    ctr_mix = sum(me[k][1] * ot[k][2] / ot[k][1] for k in cov) / ci
    P(f"■ {label}（{G} ↔ 同じ期間のほかの広告）")
    P(f"広告費 {mc:,.0f}・表示 {mi:,.0f}・クリック {mk:.0f}・1人呼ぶ値段 {mc/mk:,.0f}円｜ほかの広告 {oc/ok_:,.0f}円（×{(mc/mk)/(oc/ok_):.2f}）")
    P(f"見せる値段（1,000回）: {cpm_me:,.0f}円 ↔ ほかの広告 {cpm_ot:,.0f}円（×{cpm_me/cpm_ot:.2f}）＝ 相手の分 ×{cpm_mix/cpm_ot:.2f} × 同じ相手の中 ×{cpm_me/cpm_mix:.2f}（同じ相手ならほかの広告は {cpm_mix:,.0f}円）")
    P(f"押す割合: {ctr_me:.2%} ↔ ほかの広告 {ctr_ot:.2%}（×{ctr_me/ctr_ot:.2f}）＝ 相手の分 ×{ctr_mix/ctr_ot:.2f} × 同じ相手の中 ×{ctr_me/ctr_mix:.2f}（同じ相手ならほかの広告は {ctr_mix:.2%}）")
    exp = ctr_mix * mi
    P(f"同じ相手にほかの広告並みに押されていたらクリックは {exp:.1f} → 実際 {mk:.0f}（この数以下になる確率 {pois_le(mk, exp):.1%}）")
    P(f"1人呼ぶ値段の倍 ×{(mc/mk)/(oc/ok_):.2f} ＝ 見せる値段 ×{cpm_me/cpm_ot:.2f} ÷ 押す割合 ×{ctr_me/ctr_ot:.2f}")
    # 動画（カタログを除くほかの広告・同じ相手にそろえる）
    cv = [k for k in me if ov[k][1] > 0 and me[k][1] > 0]
    v3_me = mv / mi; v3_mix = sum(me[k][1] * ov[k][3] / ov[k][1] for k in cv) / sum(me[k][1] for k in cv)
    p_me = mk / mv if mv else 0
    p_mix = sum(me[k][1] * ov[k][2] / ov[k][1] for k in cv) / sum(me[k][1] * ov[k][3] / ov[k][1] for k in cv)
    P(f"動画: 3秒まで見た {v3_me:.1%}（同じ相手のほかの動画 {v3_mix:.1%}・×{v3_me/v3_mix:.2f}）｜見た人が押す {p_me:.1%}（同 {p_mix:.1%}・×{p_me/p_mix:.2f}）")
    P('  区分｜表示の割合（ほかの広告）｜見せる値段 グローブ ↔ ほか｜押す割合 グローブ（クリック数）↔ ほか')
    for k, v in sorted(me.items(), key=lambda x: -x[1][1])[:9]:
        if v[1] < 20: continue
        o = ot[k]
        P(f"  {k[0]} {k[1]}｜{v[1]/mi:.0%}（{o[1]/oi:.0%}）｜{v[0]/v[1]*1000:,.0f} ↔ {(o[0]/o[1]*1000 if o[1] else 0):,.0f}円｜{v[2]/v[1]:.2%}（{v[2]:.0f}）↔ {(o[2]/o[1] if o[1] else 0):.2%}")
    return me, ot
me, ot = split('meta_agegender_1216_1217_1027_raw.json', '年代×性別')
mi = sum(v[1] for v in me.values()); oi = sum(v[1] for v in ot.values())
old = lambda t, tot: sum(v[1] for k, v in t.items() if k[0] in ('45-54', '55-64', '65+')) / tot
P(f"45歳以上の表示の割合: グローブ {old(me, mi):.0%}・ほかの広告 {old(ot, oi):.0%}")
mk = sum(v[2] for v in me.values()); mc = sum(v[0] for v in me.values())
lo = mc / (mk + 2 * math.sqrt(mk)); hi = mc / max(mk - 2 * math.sqrt(mk), 1)
P(f"クリック {mk:.0f} のぶれ（±2σ）で見た1人呼ぶ値段の幅: {lo:,.0f}〜{hi:,.0f}円")
P('')
split('meta_placement_1216_1217_1027_raw.json', '配置')
P('')
P('■ キャンペーンごと（12/16〜12/17 10:27）: 見せる値段｜押す割合｜1人呼ぶ値段｜3秒まで見た｜見た人が押す｜45歳以上の表示')
camp = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
for c, k, co, im, cl, vv in load('meta_agegender_1216_1217_1027_raw.json'):
    a = camp[c]; a[0] += co; a[1] += im; a[2] += cl; a[3] += vv
    if k[0] in ('45-54', '55-64', '65+'): a[4] += im
for c, v in sorted(camp.items(), key=lambda x: -(x[1][0] / x[1][2] if x[1][2] else 0)):
    if v[1] < 300: continue
    P(f"  {c}｜{v[0]/v[1]*1000:,.0f}円｜{v[2]/v[1]:.2%}｜{(v[0]/v[2] if v[2] else 0):,.0f}円｜{v[3]/v[1]:.1%}｜{(v[2]/v[3] if v[3] else 0):.1%}｜{v[4]/v[1]:.0%}")
car = [0, 0, 0, 0]
for c in CAR:
    for i in range(4): car[i] += camp[c][i]
P(f"  年配向けの車まわり4本の合計｜{car[0]/car[1]*1000:,.0f}円｜{car[2]/car[1]:.2%}｜{car[0]/car[2]:,.0f}円｜{car[3]/car[1]:.1%}｜{car[2]/car[3]:.1%}")
g = camp[G]
P(f"  → グローブ ÷ 車まわり4本: 見せる値段 ×{(g[0]/g[1])/(car[0]/car[1]):.2f}・押す割合 ×{(g[2]/g[1])/(car[2]/car[1]):.2f}・1人呼ぶ値段 ×{(g[0]/g[2])/(car[0]/car[2]):.2f}・3秒まで見た ×{(g[3]/g[1])/(car[3]/car[1]):.2f}・見た人が押す ×{(g[2]/g[3])/(car[2]/car[3]):.2f}")
P('')
P('■ 止める線まで')
GP = 3980 - 582; line = GP * 1.5
P(f"広告費 {g[0]:,.0f}円（線 {line:,.0f}円の {g[0]/line:.0%}・あと {line-g[0]:,.0f}円）・注文 0")
sh = json.load(open('shop_newads_1028_raw.json'))['data']
v2 = sh['v2']['tableData']['rows']
ss = sum(int(r['sessions']) for r in v2); ca = sum(int(r['sessions_with_cart_additions']) for r in v2)
P(f"Shopify の印つきの来訪 {ss}・カート {ca}・商品の注文 {len(sh['s2']['tableData']['rows'])}（行数）")
s = [0, 0, 0, 0]
for i in range(4): s[i] = camp['健康サンダルv2'][i]
P(f"健康サンダルv2（10:24 停止・10:27 の取得）: 広告費 {s[0]:,.0f}・表示 {s[1]:,.0f}・クリック {s[2]:.0f}・1人 {s[0]/s[2]:,.0f}円・押す割合 {s[2]/s[1]:.2%}・3秒 {s[3]/s[1]:.1%}・見た人が押す {s[2]/s[3]:.1%}")
open('glove_cpc_1217.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
