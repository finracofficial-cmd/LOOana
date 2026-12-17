# 12/17 22時台 ユーザー「悪い日って商品全体が悪くなるの解せない」
# 悪い日に、本当に全部の商品がそろって悪くなっているのかを、保存済みのデータ（11/27〜12/16）で確かめる。
# 商品（キャンペーン）ごとに「その日の印つきの注文」と「その日の広告費 × その商品の20日の注文÷広告費」を比べる。
import csv, collections, math, statistics as st, random
D0, D1 = '2026-11-27', '2026-12-16'
AID = {}; COST = collections.defaultdict(lambda: collections.defaultdict(float))
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    AID[r['ad_id']] = r['campaign']
    if D0 <= r['date'] <= D1: COST[r['campaign']][r['date']] += float(r['cost'] or 0)
ALIAS = {'52575817432012': 'W固定スマホ車載ホルダー', '52575817434812': 'W固定スマホ車載ホルダー',
         '52585522589612': '伸縮ガラスクリーナー', '52585522590812': '伸縮ガラスクリーナー', '52592442991012': '伸縮ガラスクリーナー'}
ORD = collections.defaultdict(lambda: collections.defaultdict(int))
for r in csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')):
    if not (D0 <= r['date'] <= D1): continue
    c = AID.get(r['utm_content']) or ALIAS.get(r['utm_content'])
    if c: ORD[c][r['date']] += int(r['orders'])
days = sorted({d for c in COST for d in COST[c]})
# 20日すべてに広告費があり、印つきの注文が 60件以上の商品だけ
P = [c for c in COST if sum(1 for d in days if COST[c][d] > 0) == len(days) and sum(ORD[c].values()) >= 60]
out = [f'対象 {len(P)} 商品・{len(days)} 日（{D0}〜{D1}）: ' + '・'.join(P)]
Z = {}; EXP = {}
for c in P:
    rate = sum(ORD[c].values()) / sum(COST[c].values())
    EXP[c] = {d: COST[c][d] * rate for d in days}
    Z[c] = {d: (ORD[c][d] - EXP[c][d]) / math.sqrt(EXP[c][d]) for d in days}
# ① 店（この商品群）全体の上下のうち、商品どうしが一緒に動く分
tot_res = [sum(ORD[c][d] - EXP[c][d] for c in P) for d in days]
var_tot = st.pvariance(tot_res)
var_sum = sum(st.pvariance([ORD[c][d] - EXP[c][d] for d in days]) for c in P)
chance = sum(sum(EXP[c][d] for d in days) / len(days) for c in P)
out.append(f'① 合計の上下（分散）{var_tot:.1f} ↔ 商品ごとの上下を足したもの {var_sum:.1f} ↔ 偶然だけなら {chance:.1f}')
out.append(f'   ＝ 商品がばらばらに動くなら 合計 ≒ 足したもの。合計 ÷ 足したもの ＝ {var_tot/var_sum:.2f}（1 より大きい分が「そろって動く」分）')
# ② 商品どうしの相関（同じ日の上下）
pairs = [st.correlation([Z[a][d] for d in days], [Z[b][d] for d in days]) for i, a in enumerate(P) for b in P[i+1:]]
out.append(f'② 商品どうしの同じ日の上下の相関: 平均 {st.mean(pairs):+.2f}（{len(pairs)} 組・最小 {min(pairs):+.2f}・最大 {max(pairs):+.2f}）')
# ③ 店全体が悪かった日（合計が見込みの 8割以下）に、各商品は見込みより下だったか
bad = [d for d in days if sum(ORD[c][d] for c in P) <= 0.8 * sum(EXP[c][d] for c in P)]
good = [d for d in days if sum(ORD[c][d] for c in P) >= 1.2 * sum(EXP[c][d] for c in P)]
def share_below(ds): 
    n = sum(1 for d in ds for c in P); b = sum(1 for d in ds for c in P if ORD[c][d] < EXP[c][d]); return b, n
for name, ds in (('悪い日（合計が見込みの8割以下）', bad), ('良い日（1.2倍以上）', good), ('全部の日', days)):
    b, n = share_below(ds); out.append(f'③ {name} {len(ds)}日: 商品×日のうち見込みより下 {b}/{n}（{b/max(n,1):.0%}）・日付 {",".join(x[5:] for x in ds) if ds is not days else "—"}')
# ④ 並べ替えで確かめる: 商品ごとに日付をばらばらに入れ替えた場合の「合計 ÷ 足したもの」
random.seed(1); sims = []
for _ in range(2000):
    tot = [0.0]*len(days)
    for c in P:
        res = [ORD[c][d] - EXP[c][d] for d in days]; random.shuffle(res)
        tot = [t + x for t, x in zip(tot, res)]
    sims.append(st.pvariance(tot) / var_sum)
ge = sum(1 for s in sims if s >= var_tot/var_sum) / len(sims)
out.append(f'④ 日付をばらばらに入れ替えた 2,000 回で、合計 ÷ 足したもの が今以上になった割合 {ge:.1%}（小さいほど「そろって動く」は偶然では起きにくい）')
open('scripts/daily/ic1217/together/together_1217.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
