# 12/18 20:23 ユーザー「買う割合も減ってる気がする。いや偶然の下の方を引いてるだけか」
# 来訪あたり注文（店全体）と、広告から来た人の来訪あたり購入（utm_medium=paid）を日ごとに並べ、
# 直近の日・3日が「ふだんの日ごとのぶれ」の外かを見る。12/18 は 0〜19時台どうしで比べる。
import json, math, statistics as st
D = json.load(open('shop_rate_2023_raw.json'))['data']
def tab(a): return {r['day']: r for r in D[a]['tableData']['rows']}
ds, dsp, dor, cs, co = tab('ds'), tab('dsp'), tab('dor'), tab('cs'), tab('co')
days = sorted(ds)
full = [d for d in days if d < '2026-12-18']
out = []
def ptail(k, lam):  # P(X<=k)
    s, t = 0.0, math.exp(-lam)
    for i in range(k + 1):
        s += t; t *= lam / (i + 1)
    return s
out.append('■ 日ごと（終日・12/18 は 20:23 まで）: 来訪｜注文｜来訪あたり注文｜広告から来た人の 来訪｜購入｜割合')
for d in days:
    v, o = int(ds[d]['sessions']), int(dor[d]['orders'])
    pv, pc = int(dsp[d]['sessions']), int(dsp[d]['sessions_that_completed_checkout'])
    out.append(f"{d} {v:5d}｜{o:3d}｜{o/v:.2%}｜{pv:5d}｜{pc:3d}｜{pc/pv:.2%}")
base = [d for d in full if d <= '2026-12-13']
R = sum(int(dor[d]['orders']) for d in base) / sum(int(ds[d]['sessions']) for d in base)
RP = sum(int(dsp[d]['sessions_that_completed_checkout']) for d in base) / sum(int(dsp[d]['sessions']) for d in base)
rates = [int(dor[d]['orders']) / int(ds[d]['sessions']) for d in base]
pois = st.mean([math.sqrt(R / int(ds[d]['sessions'])) for d in base])
out.append(f"\n基準 11/20〜12/13（{len(base)}日）: 来訪あたり注文 {R:.2%}・広告から来た人 {RP:.2%}")
out.append(f"日ごとのぶれ（標準偏差）{st.pstdev(rates):.2%} ↔ 数の少なさだけのぶれ {pois:.2%}（比 {st.pstdev(rates)/pois:.2f}）")
sd_day = st.pstdev(rates)
out.append('\n■ 直近の日（基準の割合ならの見込み・この数以下の確率・日ごとのぶれで見た位置）')
for d in ['2026-12-14', '2026-12-15', '2026-12-16', '2026-12-17']:
    v, o = int(ds[d]['sessions']), int(dor[d]['orders'])
    lam = v * R
    out.append(f"{d}: 注文 {o}（見込み {lam:.1f}・以下 {ptail(o, lam):.0%}）・{(o/v - R)/sd_day:+.1f}σ")
# 12/18 は 0〜19時台どうし
cbase = [d for d in sorted(cs) if '2026-11-27' <= d <= '2026-12-13']
CR = sum(int(co[d]['orders']) for d in cbase) / sum(int(cs[d]['sessions']) for d in cbase)
v, o = int(cs['2026-12-18']['sessions']), int(co['2026-12-18']['orders'])
crates = sorted(int(co[d]['orders']) / int(cs[d]['sessions']) for d in cbase)
out.append(f"12/18（0〜19時台）: 来訪 {v}・注文 {o}（{o/v:.2%}｜同じ時刻の基準 {CR:.2%}・見込み {v*CR:.1f}・以下 {ptail(o, v*CR):.0%}）"
           f"・17日のうち今日より低い日 {sum(r < o/v for r in crates)}")
# 3日ずつの窓（店全体・終日）
out.append('\n■ 3日ずつの来訪あたり注文（終日・重なりあり）')
win = []
for i in range(len(full) - 2):
    w = full[i:i+3]
    vv = sum(int(ds[d]['sessions']) for d in w); oo = sum(int(dor[d]['orders']) for d in w)
    win.append((w[0], w[-1], oo / vv, oo, vv))
for a, b, r, oo, vv in win[-8:]:
    out.append(f"{a[5:]}〜{b[5:]} {r:.2%}（{oo}/{vv}）")
lowr = sorted(x[2] for x in win)
last = win[-1]
out.append(f"直近の3日（{last[0][5:]}〜{last[1][5:]}）{last[2]:.2%} は {len(win)}窓のうち低い方から {lowr.index(last[2])+1}番目")
# 3日の窓の標準偏差と、数の少なさだけの幅
sd3 = st.pstdev([x[2] for x in win]); m3 = st.mean([x[2] for x in win])
out.append(f"3日の窓の平均 {m3:.2%}・ぶれ ±{sd3:.2%}（直近は {(last[2]-m3)/sd3:+.1f}σ）")
# 広告から来た人（終日）直近3日 vs 基準
pv = sum(int(dsp[d]['sessions']) for d in full[-3:]); pc = sum(int(dsp[d]['sessions_that_completed_checkout']) for d in full[-3:])
out.append(f"広告から来た人 直近3日（{full[-3][5:]}〜{full[-1][5:]}）{pc}/{pv} = {pc/pv:.2%}｜基準の割合なら {pv*RP:.1f}件・以下 {ptail(pc, pv*RP):.0%}")
# カートに入れる割合
cr_base = sum(int(ds[d]['sessions_with_cart_additions']) for d in base) / sum(int(ds[d]['sessions']) for d in base)
cv = sum(int(ds[d]['sessions']) for d in full[-3:]); cc = sum(int(ds[d]['sessions_with_cart_additions']) for d in full[-3:])
out.append(f"カートに入れる割合 直近3日 {cc/cv:.2%}｜基準 {cr_base:.2%}（見込み {cv*cr_base:.0f}・以下 {ptail(cc, cv*cr_base):.1%}）")
open('rate_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
