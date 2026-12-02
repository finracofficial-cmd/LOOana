# -*- coding: utf-8 -*-
"""12/02 16時台「毎日1万円利益が取れる商品を30個出せば30万の利益。大当たりしなくても平気では？」の数字。
7日ずつ（12/01 終わりから遡る・7/19〜）に、商品ごとの利益/日（売上値引後−原価−その商品の広告費）を出し、
① 週ごとに 1万円/日以上の商品が何本あったか ② 1万円/日以上になった商品は何週続いたか ③ 10/1 以降に出した商品で 1万円/日以上の週があったのは何本か
④ 1万円/日の週の広告費と倍率（＝1本で1万円を作るのに要った広告費）。入力: w1201.py（data/daily/*.csv・6/29〜12/01）"""
import io, contextlib, os, collections
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1201.py').read(), g)
A, ALLD, agg, WIN, ACCT, MAP, CAT, S = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT'], g['MAP'], g['CAT'], g['S']
assert ALLD[-1] == '2026-12-01'
g['MULTI']['携帯電動シェーバー'] = ('携帯電動シェーバー', '携帯電動シェーバーv2')   # w1201 の MAP は v2 だけ。旧キャンペーン（6/29〜10/13）も足す（ここだけの直し）
PROD = set(S) | set(MAP) | set(g['MULTI'])
out = []
def P(s=''): print(s); out.append(s)
def tot(days):
    k = 'x' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return N, K
W = []
i = len(ALLD)
while i - 7 >= 0 and ALLD[i - 7] >= '2026-07-17':
    W.append(ALLD[i - 7:i]); i -= 7
W.reverse()
for w in W: assert len(w) == 7
TH = 10000
PW = []   # 週ごと: {商品: (利益/日, 広告費/日, 倍率)}
for w in W:
    N, K = tot(w); r = {}
    assert abs(sum(A(w, x) for x in PROD) + CAT(w) - ACCT(w)) < 1, w   # 広告費は商品とカタログに漏れなく分かれる
    for x in set(N) | {y for y in PROD if A(w, y)}:
        ad = A(w, x); gp = N.get(x, 0) - K.get(x, 0); r[x] = ((gp - ad) / 7, ad / 7, gp / ad if ad else None)
    s_ = sum(v[0] for v in r.values()) - (ACCT(w) - sum(A(w, x) for x in r)) / 7   # カタログの広告費を引いた店の利益/日
    PW.append((w, r, s_))
P(f'■ ① 7日ごとの「利益 1万円/日以上」の商品の本数（{W[0][0]}〜{W[-1][-1]}・{len(W)}週）')
for w, r, s_ in PW:
    big = sorted(((v[0], x) for x, v in r.items() if v[0] >= TH), reverse=True)
    P(f"  {w[0][5:]}〜{w[-1][5:]}: {len(big)}本・その合計 {sum(b[0] for b in big):,.0f}/日｜店の利益 {s_:,.0f}/日｜" + '・'.join(f"{x} {p/1000:.1f}千" for p, x in big))
# ② 続いた週数
P('■ ② 1万円/日以上の週があった商品と、その週数（連続した最長・合計）')
seq = collections.defaultdict(list)
for j, (w, r, s_) in enumerate(PW):
    for x, v in r.items():
        if v[0] >= TH: seq[x].append(j)
rows = []
for x, js in seq.items():
    best = cur = 1
    for a_, b_ in zip(js, js[1:]):
        cur = cur + 1 if b_ == a_ + 1 else 1; best = max(best, cur)
    rows.append((len(js), best, x, W[js[0]][0], W[js[-1]][-1]))
for n_, best, x, f, l in sorted(rows, key=lambda t: (-t[0], t[2])):
    P(f"  {x}: {n_}週（続けて最長 {best}週）・最初 {f[5:]}〜の週・最後 〜{l[5:]}の週")
P(f"  → {len(rows)}商品。合計の週数の中央値 {sorted(r[0] for r in rows)[len(rows)//2]}週・続けて最長の中央値 {sorted(r[1] for r in rows)[len(rows)//2]}週")
# ③ 10/1 以降に初めて広告費が出た商品
first = {}
for x in PROD:
    ds = [d for d in ALLD if A([d], x) > 0]
    if ds: first[x] = ds[0]
new = sorted((d, x) for x, d in first.items() if d >= '2026-10-01')
P(f"■ ③ 10/1 以降に初めて広告費が出た商品 {len(new)}本（キャンペーン名の対応表 MAP・MULTI の名前で数える）: 1万円/日以上の週があったか")
hit = 0
for d, x in new:
    wk = [(PW[j][0][0][5:], PW[j][1][x][0]) for j in range(len(PW)) if x in PW[j][1] and PW[j][0][-1] >= d]
    mx = max((p for _, p in wk), default=0); n_ = sum(1 for _, p in wk if p >= TH); hit += n_ > 0
    P(f"  {d[5:]} {x}: 1万円/日以上 {n_}週・いちばん良い週 {mx:,.0f}/日")
P(f"  → {len(new)}本のうち 1万円/日以上の週があったのは {hit}本")
# ④ 1万円/日の週の広告費・倍率
v = sorted(r[x][1] for w, r, s_ in PW for x in r if r[x][0] >= TH and r[x][1] > 0)
m = sorted(r[x][2] for w, r, s_ in PW for x in r if r[x][0] >= TH and r[x][1] > 0)
P(f"■ ④ 1万円/日以上だった商品×週（{len(v)}件）: 広告費/日 中央値 {v[len(v)//2]:,.0f}（{v[0]:,.0f}〜{v[-1]:,.0f}）・倍率 中央値 {m[len(m)//2]:.2f}（{m[0]:.2f}〜{m[-1]:.2f}）")
for b in (1.3, 1.5, 1.8, 2.0):
    P(f"  倍率 {b} で 1万円/日 に要る広告費 {TH/(b-1):,.0f}/日 → 30本で {TH/(b-1)*30:,.0f}/日")
# ⑤ 直近の週: 店の利益は何本の商品で、どの大きさで作られているか
P('■ ⑤ 週ごとの商品の利益/日の分かれ方（広告費が出た商品＋広告なしで売れた商品。カタログの広告費は別）')
for w, r, s_ in PW[-8:]:
    bands = [('1万円以上', lambda p: p >= 10000), ('5千〜1万', lambda p: 5000 <= p < 10000), ('0〜5千', lambda p: 0 <= p < 5000), ('赤字', lambda p: p < 0)]
    cat = CAT(w) / 7
    P(f"  {w[0][5:]}〜{w[-1][5:]}: 店 {s_:,.0f}/日（カタログ −{cat:,.0f}）｜" + '｜'.join(f"{lab} {sum(1 for v in r.values() if f(v[0]))}本 {sum(v[0] for v in r.values() if f(v[0])):+,.0f}" for lab, f in bands))
w = ALLD[-5:]; N, K = tot(w); x = '2WAY防眩サンバイザー'; ad = A(w, x); gp = N.get(x, 0) - K.get(x, 0)
P(f"  サンバイザー（11/27 14:57〜12/01・{len(w)}日）: 利益 {gp-ad:,.0f}・1日 {(gp-ad)/len(w):,.0f}・倍率 {gp/ad:.2f}・広告費 1日 {ad/len(w):,.0f}（初日は約9時間）")
open(D0 + 'small_1202.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
# ⑥ 直近の週の 5千円以上の商品と、10/1 以降に出した商品で 5千円/日以上の週があった本数・続いた週数
w, r, s_ = PW[-1]
P('■ ⑥ 11/25〜12/01 の 5千円/日以上の商品: ' + '・'.join(f"{x} {v[0]:,.0f}（倍率 {v[2]:.2f}・広告費 {v[1]:,.0f}）" for x, v in sorted(r.items(), key=lambda t: -t[1][0]) if v[0] >= 5000 and v[2]))
for th in (5000, 10000):
    got = []
    for d, x in new:
        n_ = sum(1 for j in range(len(PW)) if x in PW[j][1] and PW[j][0][-1] >= d and PW[j][1][x][0] >= th)
        if n_: got.append((x, n_))
    P(f"  10/1 以降に出した {len(new)}本のうち {th:,}円/日以上の週があったのは {len(got)}本（" + '・'.join(f"{x} {n_}週" for x, n_ in got) + "）")
tw = [x[0] for x in rows]; avg = sum(tw) / len(tw); med = sorted(tw)[len(tw) // 2]
for L in (5, 10, 30):
    P(f"  計算上の目安: 1万円/日の商品を同時に {L}本 保つには、1本が続く週数 平均 {avg:.1f}週なら 毎週 {L/avg:.1f}本・中央値 {med}週なら 毎週 {L/med:.1f}本 の新しい1万円商品が要る")
open(D0 + 'small_1202.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
