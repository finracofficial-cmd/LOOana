# -*- coding: utf-8 -*-
"""12/12 15時台 ユーザー「新キャンペーンで新しい広告にするかインソール」。入力: data/daily/*.csv（〜12/11 の終日）・scripts/daily/w1211.py。数字はこのスクリプトに書かない。
出すもの: 前回の出し直し（v3・11/16〜）の最初の2日・7日・通算と、新しいキャンペーンを見る線（事故停止・1人呼ぶ値段・倍率）。"""
import io, contextlib, csv, collections, os
os.chdir('/home/user/LOOana'); out = []
def P(s=''): print(s); out.append(s)
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1211.py').read(), g)
WIN, agg, A, ALLD, COST, PRICE = g['WIN'], g['agg'], g['A'], g['ALLD'], g['COST'], g['PRICE']
n = '快適マジックインソール'
V = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['campaign'].startswith(n):
        for k in ('cost', 'imp', 'link_clicks'): V[(r['campaign'], r['date'])][k] += float(r[k] or 0)
def W(a, b, camp='快適マジックインソール v3'):
    days = [d for d in ALLD if a <= d <= b]; key = 'x' + a + b; WIN[key] = days; N, DC, Q, K = agg(days, key)
    m = collections.Counter()
    for d in days: m.update(V[(camp, d)])
    return dict(n=len(days), s=N.get(n, 0), q=Q.get(n, 0), gp=N.get(n, 0) - K.get(n, 0), a=A(days, n), clk=m['link_clicks'], cost=m['cost'], imp=m['imp'])
def line(lab, w):
    P(f"  {lab}（{w['n']}日）: 広告費 {w['a']:,.0f}・{w['q']}個・倍率 {w['gp']/w['a']:.2f}・利益 {w['gp']-w['a']:+,.0f}｜クリック {w['clk']:.0f}・クリック率 {100*w['clk']/w['imp']:.2f}%・1人呼ぶ値段 {w['cost']/w['clk']:.0f}円・来た1人から残る粗利 {w['gp']/w['clk']:.0f}円")
P(f"■ 快適マジックインソール: 売価 {PRICE[n]:,}・原価 {COST[n]}（データの持ち方）")
P('■ 前回の出し直し（v3・11/16〜・同じ動画で新しいキャンペーン）')
d2 = W('2026-11-17', '2026-11-18'); line('丸2日 11/17〜18', d2)
d1 = W('2026-11-16', '2026-11-17'); line('1〜2日目 11/16〜17（11/16 は旧キャンペーンの分も商品の売上に入る）', d1)
w1 = W('2026-11-16', '2026-11-22'); line('最初の7日 11/16〜22', w1)
w12 = W('2026-11-16', '2026-11-29'); line('最初の2週 11/16〜29', w12)
al = W('2026-11-16', '2026-12-11'); line('通算 11/16〜12/11', al)
w7 = W('2026-12-05', '2026-12-11'); line('直近7日 12/05〜12/11', w7)
old = W('2026-11-03', '2026-11-15', '快適マジックインソール'); line('出し直す前の旧キャンペーン 11/03〜15', old)
P('■ 新しいキャンペーンを見る線')
r_good = w12['gp'] / w12['clk']; r_now = w7['gp'] / w7['clk']
P(f"  来た1人から残る粗利: 前回の最初の2週 {r_good:.0f}円 ／ 直近7日 {r_now:.0f}円")
P(f"  1人呼ぶ値段の線（前回の最初の2週の買われ方なら）: 1.25 ＝ {r_good/1.25:.0f}円以下・1.5 ＝ {r_good/1.5:.0f}円以下 ／（直近7日の買われ方なら）1.25 ＝ {r_now/1.25:.0f}円以下")
unit = w12['gp'] / w12['q']
P(f"  1個あたりの粗利（最初の2週の実績）{unit:,.0f}円 → 広告費1万円あたり 1.25 ＝ {12500/unit:.1f}個・1.5 ＝ {15000/unit:.1f}個")
open('scripts/daily/ic1212/insole_new/insole_new_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
