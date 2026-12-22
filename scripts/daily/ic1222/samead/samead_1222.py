# -*- coding: utf-8 -*-
# 12/22 19時台 ユーザー「動画は変わってないのに、来る人の購入率が変わってる。これはどういう意味？」
# 同じ広告（同じ動画）だけで、日ごとの買う割合（印つきの注文 ÷ クリック）の動きを、数の少なさだけの動きと比べる。保存済みファイルだけ・新しい取得なし
import csv, collections, datetime, math, random, statistics as st
AL = {'52575817432012': '52550574687012', '52575817434812': '52550574687012', '52594100228212': '52594099333012', '52592442991012': '52592441998612'}
S, E, SKIP = '2026-10-30', '2026-12-21', {'2026-12-14'}
clk = collections.defaultdict(lambda: collections.defaultdict(int)); nm = {}; cost = collections.defaultdict(float)
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if S <= r['date'] <= E and r['date'] not in SKIP:
        clk[r['ad_id']][r['date']] += int(float(r['link_clicks'] or 0)); nm[r['ad_id']] = f"{r['adset']} 広告{r['ad']}"
odr = collections.defaultdict(lambda: collections.defaultdict(int))
for r in csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')):
    if S <= r['date'] <= E and r['date'] not in SKIP:
        odr[AL.get(r['utm_content'], r['utm_content'])][r['date']] += int(float(r['orders'] or 0))
D = lambda s: datetime.date.fromisoformat(s)
days = sorted({d for a in clk for d in clk[a]})
use = [a for a in clk if a in odr and sum(clk[a].values()) >= 800 and sum(odr[a].values()) >= 25]
out = []; P = lambda s='': out.append(s)
P(f'同じ広告（同じ動画）{len(use)}本・{S}〜{E}（12/14 の Meta の障害の日は除く）・買う割合＝その広告の印つきの注文 ÷ クリック')
P('■ ① 広告1本ずつ: 日ごとの買う割合（クリック30以上の日）')
cells = []   # (ad, day, o, e)
for a in sorted(use, key=lambda x: -sum(clk[x].values())):
    ds = [d for d in days if clk[a].get(d, 0) >= 30]
    if len(ds) < 10: continue
    C, O = sum(clk[a][d] for d in ds), sum(odr[a].get(d, 0) for d in ds); p = O / C
    x2 = sum((odr[a].get(d, 0) - clk[a][d]*p)**2 / (clk[a][d]*p) for d in ds)
    rs = sorted(odr[a].get(d, 0)/clk[a][d]*100 for d in ds)
    P(f"  {nm[a]}: {len(ds)}日・{C:,}人・平均 {p*100:.2f}件/100人・日ごとの幅 {rs[len(rs)//10]:.1f}〜{rs[-1-len(rs)//10]:.1f}（下から1割〜上から1割）・動き ÷ 数の少なさだけの動き ＝ {math.sqrt(x2/(len(ds)-1)):.2f}倍")
# 見込み: 同じ広告の前後7日（その日を除く）の割合
for a in use:
    for d in days:
        c = clk[a].get(d, 0)
        if c < 10: continue
        nb = [x for x in days if x != d and abs((D(x)-D(d)).days) <= 7]
        C = sum(clk[a].get(x, 0) for x in nb); O = sum(odr[a].get(x, 0) for x in nb)
        if C < 150: continue
        cells.append((a, d, odr[a].get(d, 0), c*(O+0.5)/C))
def disp(z):   # 見込みの推定誤差は無視（少し大きめに出る）
    return math.sqrt(sum((o-e)**2 for o, e in z)/sum(e for o, e in z))
P(''); P('■ ② 広告×日の動きと、その日の全部の広告を足した動き（見込み＝同じ広告の前後7日）')
r1 = disp([(o, e) for _, _, o, e in cells])
by = collections.defaultdict(lambda: [0, 0.0])
for a, d, o, e in cells: by[d][0] += o; by[d][1] += e
z = [(v[0], v[1]) for d, v in by.items() if v[1] >= 15]
r2 = disp(z)
P(f'  広告1本×1日 {len(cells)}個: 数の少なさだけの {r1:.2f}倍 ／ 全部の広告を足した1日 {len(z)}日: {r2:.2f}倍')
# 同じ日の広告どうしは一緒に動くか: 残差の標準化の積の平均
S1 = collections.defaultdict(list)
for a, d, o, e in cells:
    if e >= 1: S1[d].append((o-e)/math.sqrt(e))
pr = [x*y for d, v in S1.items() for i, x in enumerate(v) for y in v[i+1:]]
c0 = sum(pr)/len(pr)
# 日の札を広告の中で混ぜて、同じくらいの一緒の動きが出る割合
random.seed(1); cnt = 0; N = 2000
adr = collections.defaultdict(list)
for a, d, o, e in cells:
    if e >= 1: adr[a].append((d, (o-e)/math.sqrt(e)))
for _ in range(N):
    T = collections.defaultdict(list)
    for a, v in adr.items():
        q = [x for _, x in v]; random.shuffle(q)
        for (d, _), x in zip(v, q): T[d].append(x)
    s = n = 0
    for v in T.values():
        t = sum(v); s += (t*t - sum(x*x for x in v))/2; n += len(v)*(len(v)-1)/2
    cnt += (s/n >= c0)
P(f'  同じ日の広告どうしの一緒の動き（相関）{c0:+.3f}（日の札を混ぜた 2,000回でこれ以上 {cnt/N:.1%}）')
v2 = max(0, r2**2-1); m = st.mean(v[1] for v in z)
P(f'  店の1日（広告の印つき 平均 {m:.0f}件）の動きのうち、数の少なさで説明できる分 {1/r2**2:.0%}・残り（その日に共通の何か）{1-1/r2**2:.0%}＝1日の買う割合を ±{math.sqrt(v2/m)*100:.0f}% ほど動かす大きさ')
P(''); P('■ ③ いまも出ている同じ広告だけ: 土日 12/19〜20 と 月 12/21（広告の印つき・終日）')
A = B = CA = CB = 0; k = 0
for a in use + [x for x in clk if x not in use]:
    w = sum(clk[a].get(d, 0) for d in ('2026-12-19', '2026-12-20')); q = clk[a].get('2026-12-21', 0)
    if w >= 20 and q >= 10 and 'カタログ' not in nm[a]:   # カタログの注文は別の印（Facebook_UA）で入るので外す
        k += 1; ow = sum(odr[a].get(d, 0) for d in ('2026-12-19', '2026-12-20')); oq = odr[a].get('2026-12-21', 0)
        CA += w; CB += q; A += ow; B += oq
        P(f"  {nm[a]}: 土日 {w}人 {ow}件（{ow/w*100:.1f}）→ 月 {q}人 {oq}件（{oq/q*100:.1f}）")
P(f'  合計 {k}本: {A/CA*100:.2f} → {B/CB*100:.2f}件/100人')
le = lambda k, m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
P(f'  土日の割合のままなら 月曜は {CB*A/CA:.1f}件 → 実際 {B}件（この数以下 {le(B, CB*A/CA):.0%}）')
P('  例: 100人に3人買う広告に1日70人来る日＝見込み 2.1件。0件 %.0f%%・1件 %.0f%%・2〜3件 %.0f%%・4件以上 %.0f%%' % (le(0,2.1)*100, (le(1,2.1)-le(0,2.1))*100, (le(3,2.1)-le(1,2.1))*100, (1-le(3,2.1))*100))
P(f'  伸縮ガラスクリーナー 主の広告A: ふだん 3.56件/100人。土日 193人なら見込み {193*.0356:.1f} → 10件（以上 {1-le(9,193*.0356):.0%}）・月 75人なら {75*.0356:.1f} → 1件（以下 {le(1,75*.0356):.0%}）')
# その日に共通の動きが、あるとしてもどれくらいまでか（カイ二乗の下側5%点・ウィルソン・ヒルファティ近似）
n = len(z); q05 = n*(1-2/(9*n)-1.645*math.sqrt(2/(9*n)))**3; up = max(0, r2**2*n/q05-1)
P(f'  その日の全部の広告に共通の動きは、あるとしても ±{math.sqrt(up/m)*100:.0f}% まで（95%の上限）')
P(''); P('■ ④ 週ごと（同じ広告の中で比べた買う割合・見る人が押す割合。クリック・表示で重みづけ）')
vi = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if S <= r['date'] <= E and r['date'] not in SKIP and r['ad_id'] in use:
        t = vi[r['ad_id']][r['date']]; t[0] += int(float(r['imp'] or 0)); t[1] += int(float(r['link_clicks'] or 0))
wk = lambda d: (D(d) - datetime.timedelta(days=D(d).weekday())).isoformat()
W = collections.defaultdict(lambda: [0, 0.0, 0, 0.0])
for a in use:
    ds = [d for d in days if clk[a].get(d, 0)]
    p = sum(odr[a].get(d, 0) for d in ds)/sum(clk[a][d] for d in ds); I = sum(vi[a][d][0] for d in ds); q = sum(vi[a][d][1] for d in ds)/I
    for d in ds:
        t = W[wk(d)]; t[0] += odr[a].get(d, 0); t[1] += clk[a][d]*p; t[2] += vi[a][d][1]; t[3] += vi[a][d][0]*q
for w, t in sorted(W.items()):
    if t[1] >= 30: P(f'  {w} の週: 買う割合 ×{t[0]/t[1]:.2f}（{t[0]}件・見込み {t[1]:.0f}・数の少なさの幅 ±{2/math.sqrt(t[1])*100:.0f}%）｜押す割合 ×{t[2]/t[3]:.2f}')
open('scripts/daily/ic1222/samead/samead_1222.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
