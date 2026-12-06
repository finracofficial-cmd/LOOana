# 12/06 15時台 ユーザー「ナノガラス脱毛パッドの新しい動画は、既存に入れたら崩壊するから別キャンペーン？新規じゃないとだめ？どの程度で判断する？」
# 過去にナノガラス脱毛パッドで新しい動画を「同じ広告セットに足した」ときと「別の広告セットで出した」ときの、お金の付き方と成績（Meta・月×広告）
import json, math, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
R = []
for l in json.load(open(D + 'month_ad_video_0510_1205_raw.json', encoding='utf-8'))['data']['data'].split('\n')[1:]:
    c = [x.strip().strip('"') for x in l.strip().split(',')]
    if c[1] != 'ナノガラス脱毛パッド': continue
    v = [0.0 if x in ('null', '') else float(x) for x in c[5:]]; R.append((c[0][5:], c[2], c[3], v))
out = []; P = out.append
P('■ ナノガラス脱毛パッド: 月×広告セット×広告（Meta）。広告費｜押す人（100回見せて）｜1人呼ぶ値段｜Meta 購入/1万円')
for m, aset, ad, v in R:
    if v[0] < 1000: continue
    cost, imp, clk, v3, thru, lpv, pur = v
    P(f"  {int(m)}月 {aset} の {ad}: {cost:>10,.0f}円｜{clk/imp*100:.2f}人｜{cost/clk:.0f}円｜{pur/cost*1e4:.2f}")
A = {m: v for m, s, a, v in R if s == 'ナノガラス脱毛パッド２' and a == 'A'}
P('■ 別の広告セット（ナノガラス脱毛パッド３（BC検証用））の広告「B - コピー」÷ 同じ月の A（Meta 購入/1万円・幅 ±2σ）')
for m, s, a, v in R:
    if s == 'ナノガラス脱毛パッド３（BC検証用）' and a == 'B - コピー' and v[6] >= 50:
        x = A[m]; r = (v[6] / v[0]) / (x[6] / x[0]); se = math.sqrt(1 / v[6] + 1 / x[6])
        P(f"  {int(m)}月: B - コピー {v[6]/v[0]*1e4:.2f} ↔ A {x[6]/x[0]*1e4:.2f} → ×{r:.2f}（幅 ×{r*math.exp(-2*se):.2f}〜×{r*math.exp(2*se):.2f}）・呼ぶ値段 {v[0]/v[2]:.0f} ↔ {x[0]/x[2]:.0f}円")
jul = {a: v for m, s, a, v in R if m == '07' and s == 'ナノガラス脱毛パッド２'}
tot = sum(v[0] for v in jul.values())
P(f"■ 7月に同じ広告セット（ナノガラス脱毛パッド２）へ足した B・C の取り分: " + '・'.join(f"{a} {v[0]:,.0f}円（{v[0]/tot:.2%}）" for a, v in jul.items()))
open(D + 'nano_newcr_1206.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
