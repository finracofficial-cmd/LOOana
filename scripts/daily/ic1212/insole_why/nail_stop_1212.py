# -*- coding: utf-8 -*-
"""12/12 15時台 ユーザー「爪やすり止めた方がいい？」。入力: data/daily/*.csv（〜12/11 の終日）・scripts/daily/w1211.py。数字はこのスクリプトに書かない。
出すもの: 12/07〜12/13 の7日が 1.25 に届く確率（残り2日）と、12/14 朝まで待った場合の損得の幅・インソールの「押す人だけ戻った場合」の倍率。"""
import io, contextlib, math, os
os.chdir('/home/user/LOOana'); out = []
def P(s=''): print(s); out.append(s)
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1211.py').read(), g)
WIN, agg, A, ALLD, COST, PRICE = g['WIN'], g['agg'], g['A'], g['ALLD'], g['COST'], g['PRICE']
def W(name, a, b):
    days = [d for d in ALLD if a <= d <= b]; key = 'x' + a + b + name; WIN[key] = days; N, DC, Q, K = agg(days, key)
    return dict(days=len(days), s=N.get(name, 0), q=Q.get(name, 0), gp=N.get(name, 0) - K.get(name, 0), a=A(days, name))
pge = lambda k, l: 1 - sum(math.exp(-l + x * math.log(l) - math.lgamma(x + 1)) for x in range(int(k)))
n = 'ナノガラス爪やすり'; BUD = 6500; unit = PRICE[n] - COST[n]
w5 = W(n, '2026-12-07', '2026-12-11'); w6 = W(n, '2026-12-06', '2026-12-11'); al = W(n, '2026-11-29', '2026-12-11'); l5 = W(n, '2026-12-08', '2026-12-11')
need_gp = 1.25 * (w5['a'] + 2 * BUD) - w5['gp']; need_u = need_gp / unit
P('■ ナノガラス爪やすり: 12/14 朝の判定（12/07〜12/13 の7日が 1.25 以上か）に届く見込み')
P(f"  12/07〜12/11: 広告費 {w5['a']:,.0f}・粗利 {w5['gp']:,.0f}・倍率 {w5['gp']/w5['a']:.2f}・利益 {w5['gp']-w5['a']:+,.0f}｜残り2日（日予算 {BUD:,} どおり）で粗利があと {need_gp:,.0f}円＝{need_u:.1f}個（1個の粗利 {unit:,}円）")
for lab, w in (('12/06〜12/11 の売れ方', w6), ('12/08〜12/11 の売れ方（0個の 12/07 を除く）', l5), ('出してからの通算の売れ方', al)):
    per = w['q'] / w['a'] * BUD * 2; ex = per * unit - 2 * BUD
    P(f"  {lab}（広告費1万円あたり {10000*w['q']/w['a']:.2f}個）: 残り2日の見込み {per:.1f}個 → {math.ceil(need_u)}個以上は {pge(math.ceil(need_u), per):.1%}｜2日続けた場合の利益の見込み {ex:+,.0f}円")
P(f"  出してから 11/29〜12/11: 倍率 {al['gp']/al['a']:.2f}・利益 {al['gp']-al['a']:+,.0f}（{al['q']}個）")
P('  ※ 個数はまとめ買いでかたまるので、確率は目安。基準では動かせるのは 12/14 から（12/11 に下げた）・基準2 なら −20%')
i = '快適マジックインソール'
w2 = W(i, '2026-11-23', '2026-11-29'); w4 = W(i, '2026-12-07', '2026-12-11'); w7 = W(i, '2026-12-05', '2026-12-11')
import csv, collections
V = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['campaign'] == '快適マジックインソール v3':
        for k in ('cost', 'link_clicks'): V[r['date']][k] += float(r[k] or 0)
def cpc(a, b): return sum(V[d]['cost'] for d in V if a <= d <= b) / sum(V[d]['link_clicks'] for d in V if a <= d <= b)
def clk(a, b): return sum(V[d]['link_clicks'] for d in V if a <= d <= b)
c2 = cpc('2026-11-23', '2026-11-29'); c4 = cpc('2026-12-07', '2026-12-11'); c7 = cpc('2026-12-05', '2026-12-11')
r4 = w4['gp'] / clk('2026-12-07', '2026-12-11'); r7 = w7['gp'] / clk('2026-12-05', '2026-12-11'); r2 = w2['gp'] / clk('2026-11-23', '2026-11-29')
P('■ 快適マジックインソール v3: 動画で「押す人」だけが戻った場合（来た人の買い方は今のまま）')
P(f"  2週目（いちばん安く呼べた週）の1人呼ぶ値段 {c2:.0f}円・残る粗利 {r2:.0f}円 ／ 4週目 {c4:.0f}円・{r4:.0f}円 ／ 直近7日 {c7:.0f}円・{r7:.0f}円")
P(f"  1人呼ぶ値段だけ 2週目の {c2:.0f}円に戻る → 倍率 {r4/c2:.2f}（4週目の買い方）・{r7/c2:.2f}（直近7日の買い方）＝1.25 に届かない")
P(f"  逆に買い方だけ 2週目（{r2:.0f}円）に戻る → いまの {c7:.0f}円でも 倍率 {r2/c7:.2f}")
open('scripts/daily/ic1212/insole_why/nail_stop_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
