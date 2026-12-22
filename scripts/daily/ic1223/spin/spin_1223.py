# -*- coding: utf-8 -*-
"""12/23 00時台 ユーザー「スピンはなんで1人値段高いの？どうにかならん？」
電動スピンスクラバー（12/19〜12/22・広告A と B の合計）の1人呼ぶ値段を、見せる値段 ÷ 押す割合 に分け、
それぞれを「相手（年代×性別・配置）の分」と「同じ相手の中の差」に分ける。比べる相手は同じ4日のほかの自社広告。"""
import json, collections, math
f = lambda v: float(v) if v not in ('null', '', None) else 0.0
G, CAT = '電動スピンスクラバー', 'カタログ全部（テスト）'
def load(fn):
    r = []
    for l in json.load(open(fn, encoding='utf-8'))['data']['data'].splitlines()[1:]:
        p = l.strip().split(','); r.append((p[0], (p[1], p[2]), *map(f, p[3:7])))
    return r
out = []; P = out.append
le = lambda k, m: sum(math.exp(-m) * m ** i / math.factorial(i) for i in range(int(k) + 1))
def split(rows, label, drop=lambda k: False):
    me = collections.defaultdict(lambda: [0.0] * 4); ot = collections.defaultdict(lambda: [0.0] * 4); ov = collections.defaultdict(lambda: [0.0] * 4)
    for c, k, *v in rows:
        if drop(k): continue
        for t in ([me] if c == G else [ot] + ([ov] if c != CAT else [])):
            for i in range(4): t[k][i] += v[i]
    s = lambda t, i: sum(v[i] for v in t.values())
    c, im, k_, vv = (s(me, i) for i in range(4)); oc, oi, ok, _ = (s(ot, i) for i in range(4))
    cov = [k for k in me if me[k][1] and ot[k][1]]; ci = sum(me[k][1] for k in cov)
    mc = sum(me[k][1] * ot[k][0] / ot[k][1] for k in cov) / ci * 1000; mr = sum(me[k][1] * ot[k][2] / ot[k][1] for k in cov) / ci
    a, b, r, q = c / im * 1000, oc / oi * 1000, k_ / im, ok / oi
    P(f"■ {label}: 広告費 {c:,.0f}・表示 {im:,.0f}・{k_:.0f}クリック・1人 {c/k_:,.0f}円（±2σ {c/(k_+2*k_**.5):,.0f}〜{c/(k_-2*k_**.5):,.0f}）｜ほかの広告 {oc/ok:,.0f}円 ＝ ×{(c/k_)/(oc/ok):.2f}")
    P(f"  見せる値段 {a:,.0f}円｜{b:,.0f}円 ＝ ×{a/b:.2f}（相手の分 ×{mc/b:.2f} × 同じ相手の中 ×{a/mc:.2f}）")
    P(f"  押す割合 {r:.2%}｜{q:.2%} ＝ ×{r/q:.2f}（相手の分 ×{mr/q:.2f} × 同じ相手の中 ×{r/mr:.2f}・同じ相手なら {mr*im:.0f}クリック → 実際 {k_:.0f}・この数以下 {le(k_, mr*im):.2%}）")
    P(f"  相手の分だけの1人の値段 ×{(mc/b)/(mr/q):.2f}・同じ相手の中 ×{(a/mc)/(r/mr):.2f}・押す割合だけ同じ相手のほかの広告並みなら {a/1000/mr:,.0f}円・見せる値段だけ並みなら {mc/1000/r:,.0f}円・両方なら {mc/1000/mr:,.0f}円")
    cv = [k for k in me if me[k][1] and ov[k][1]]; ii = sum(me[k][1] for k in cv)
    v3 = sum(me[k][1] * ov[k][3] / ov[k][1] for k in cv) / ii; pr = sum(me[k][1] * ov[k][2] / ov[k][1] for k in cv) / (v3 * ii)
    P(f"  動画: 3秒まで見た {vv/im:.1%}（同じ相手のほかの動画 {v3:.1%}・×{vv/im/v3:.2f}）｜見た人が押す {k_/vv:.1%}（同 {pr:.1%}・×{k_/vv/pr:.2f}）")
    P('  区分｜広告費の割合（ほか）｜見せる値段 ↔ ほか｜押す割合（クリック）↔ ほか')
    for k, v in sorted(me.items(), key=lambda x: -x[1][0])[:9]:
        o = ot[k]
        if o[1]: P(f"   {k[0]} {k[1]}｜{v[0]/c:.0%}（{o[0]/oc:.0%}）｜{v[0]/v[1]*1000:,.0f} ↔ {o[0]/o[1]*1000:,.0f}円｜{v[2]/v[1]:.2%}（{v[2]:.0f}）↔ {o[2]/o[1]:.2%}")
    P(''); return a, r, vv / im, k_ / vv
A = split(load('meta_agegender_1219_1222_raw.json'), '年代×性別')
split(load('meta_place_1219_1222_raw.json'), '配置')
split(load('meta_place_1219_1222_raw.json'), '配置（Threads を除く）', lambda k: k[0] == 'threads')
a, r, v, p = A
P(f"もし見た人が押す割合が {p:.1%} → 8% になったら（ほかは同じ）: 1人 {a/1000/(v*.08):,.0f}円・10%なら {a/1000/(v*.10):,.0f}円")
open('spin_1223.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
