# -*- coding: utf-8 -*-
"""12/18 08時台 ユーザー「マルチクリップは停止がいい？」
360°マルチクリップ車載スマホホルダーを、出してから（11/16〜）7日ずつで並べる。数字は data/daily だけ（新しい取得なし）。
利益 = 売上（値引後）− 原価 − 広告費。1人呼ぶ値段・押す割合は daily_ad_video.csv（キャンペーン全体＝広告A・B・C）。"""
import csv, sys, collections, datetime, math
R = '/home/user/LOOana/'
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
N = '360°マルチクリップ車載スマホホルダー'
S = {r['date']: r for r in g['series'](N)}
V = collections.defaultdict(lambda: [0.0, 0, 0, 0])
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    if '360' in r['campaign']:
        a = V[r['date']]; a[0] += float(r['cost']); a[1] += int(float(r['imp'])); a[2] += int(float(r['link_clicks'])); a[3] += int(float(r['video_3s'] or 0))
first = min(d for d in S if (S[d]['ad'] or 0) > 0)
END = datetime.date(2026, 12, 17)
out = []; P = out.append
P(f'■ {N}（広告の最初の日 {first}・〜{END}）')
P('期間｜個数｜広告費｜粗利｜利益｜倍率｜クリック｜1人呼ぶ値段｜1,000回見せる値段｜押す割合｜来た1人から残る粗利｜1.25 に要る1人呼ぶ値段')
def win(a, b, tag):
    ds = [(a + datetime.timedelta(k)).isoformat() for k in range((b - a).days + 1)]
    ad = sum((S[d]['ad'] or 0) for d in ds if d in S); pr = sum((S[d]['profit'] or 0) for d in ds if d in S)
    q = sum((S[d].get('qty') or 0) for d in ds if d in S)
    gp = pr + ad
    c = sum(V[d][0] for d in ds); i = sum(V[d][1] for d in ds); k = sum(V[d][2] for d in ds)
    P(f"{tag}｜{q}｜{ad:,.0f}｜{gp:,.0f}｜{pr:+,.0f}｜{gp/ad:.2f}｜{k}｜{c/k:.0f}円｜{c/i*1000:,.0f}円｜{k/i:.2%}｜{gp/k:.0f}円｜{gp/k/1.25:.0f}円")
    return dict(ad=ad, gp=gp, pr=pr, q=q, k=k, c=c)
e = END; ws = []
while e - datetime.timedelta(6) >= datetime.date.fromisoformat(first):
    ws.append((e - datetime.timedelta(6), e)); e -= datetime.timedelta(7)
if e >= datetime.date.fromisoformat(first): ws.append((datetime.date.fromisoformat(first), e))
res = [win(a, b, f'{a:%m/%d}〜{b:%m/%d}') for a, b in reversed(ws)]
P('')
tot = win(datetime.date.fromisoformat(first), END, '通算')
l14 = win(END - datetime.timedelta(13), END, '直近14日')
l7 = res[-1]
P('')
P('■ 日ごと（直近14日）: 日｜個数｜広告費｜利益｜倍率')
for k in range(13, -1, -1):
    d = (END - datetime.timedelta(k)).isoformat(); r = S.get(d)
    if r and (r['ad'] or 0) > 0: P(f"  {d[5:]}｜{r.get('qty') or 0}｜{r['ad']:,.0f}｜{r['profit']:+,.0f}｜{(r['profit'] + r['ad']) / r['ad']:.2f}")
# 続けた場合の見込み（計算上の目安）: 日予算 4,000／3,200 で、直近7日・直近14日の倍率が続いたとき
P('')
P('■ 続けた場合の1日の利益（計算上の目安＝日予算 ×（倍率 − 1））')
for b in (4000, 3200):
    P(f"  日予算 {b:,}円: 直近7日の倍率 {l7['gp']/l7['ad']:.2f} なら {b*(l7['gp']/l7['ad']-1):+,.0f}円/日・直近14日の倍率 {l14['gp']/l14['ad']:.2f} なら {b*(l14['gp']/l14['ad']-1):+,.0f}円/日")
# 直近7日の注文の少なさは偶然の範囲か: 直近14日より前の14日の「クリックあたりの個数」で見込む（個数で見るので粗い）
p14 = win(END - datetime.timedelta(27), END - datetime.timedelta(14), '（参考）その前の14日')
lam = p14['q'] / p14['k'] * l7['k']
cdf = sum(math.exp(-lam) * lam ** x / math.factorial(x) for x in range(int(l7['q']) + 1))
P(f"■ 直近7日の個数 {l7['q']}個: その前の14日（12/04 より前）の買われ方なら {lam:.1f}個 → この数以下 {cdf:.0%}（個数で数えた粗い見方）")
open('clip_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
