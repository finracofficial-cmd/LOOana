# -*- coding: utf-8 -*-
"""12/12 15時ごろ ユーザー「爪やすりは微妙？／インソールは cr 追加した方がいいかな」。
入力: data/daily/*.csv（〜12/11 の終日）・scripts/daily/w1211.py（商品ごとの売上・原価・広告費）・shop_funnel_nail_insole_raw.json（広告の印つきの来訪 → カート → 決済画面 → 購入・日ごと・12/12 は途中）
・../h13/meta_adset_today_1450_raw.json（12/12 途中の Meta）。数字はこのスクリプトに書かない。日中の数字（12/12）では予算の提案をしない。"""
import io, contextlib, json, csv, math, collections, os
os.chdir('/home/user/LOOana'); HERE = 'scripts/daily/ic1212/nail_insole/'
out = []
def P(s=''): print(s); out.append(s)
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1211.py').read(), g)
WIN, agg, A, ALLD = g['WIN'], g['agg'], g['A'], g['ALLD']
def W(days):
    key = 'x' + '_'.join(days); WIN[key] = days; N, DC, Q, K = agg(days, key); return N, Q, K
V = collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    c = V[(r['campaign'], r['date'])]
    for k in ('cost', 'imp', 'link_clicks', 'video_3s', 'purchases'): c[k] += float(r[k] or 0)
F = json.load(open(HERE + 'shop_funnel_nail_insole_raw.json'))['data']
FUN = {}
for key in ('n', 'i'):
    assert not F[key]['parseErrors']
    FUN[key] = {r['day'][:10]: [int(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')] for r in F[key]['tableData']['rows']}
def rng(a, b): return [d for d in ALLD if a <= d <= b]
def row(name, camp, fk, days, label):
    N, Q, K = W(days); s = N.get(name, 0); q = Q.get(name, 0); k = K.get(name, 0); a = A(days, name)
    m = collections.Counter()
    for d in days: m.update(V[(camp, d)])
    f = [sum(FUN[fk].get(d, [0, 0, 0, 0])[i] for d in days) for i in range(4)]
    clk = m['link_clicks']; gp = s - k
    P(f"  {label}（{len(days)}日）: 広告費 {a:,.0f}（1日 {a/len(days):,.0f}）・{q}個・売上 {s:,.0f}・倍率 {gp/a:.2f}・利益 {gp-a:+,.0f}（1日 {(gp-a)/len(days):+,.0f}）"
      f"｜見せる値段 {1000*m['cost']/m['imp']:,.0f}円・クリック率 {100*clk/m['imp']:.2f}%・1人呼ぶ値段 {m['cost']/clk:.0f}円・②{100*m['video_3s']/m['imp']:.1f}%・③{100*clk/m['video_3s']:.1f}%"
      f"｜来た1人から残る粗利 {gp/clk:.0f}円（1.25 の線 {gp/clk/1.25:.0f}円・1.5 の線 {gp/clk/1.5:.0f}円）｜印つきの来訪 {f[0]}・カート {f[1]}（{100*f[1]/f[0]:.1f}%）・決済画面 {f[2]}・購入 {f[3]}（来訪あたり {100*f[3]/f[0]:.2f}%・決済画面から {100*f[3]/max(1,f[2]):.0f}%）")
    return dict(a=a, gp=gp, clk=clk, f=f, m=m)
TD = json.load(open('scripts/daily/ic1212/h13/meta_adset_today_1450_raw.json'))['data']
today = {}
for l in TD.splitlines()[1:]:
    q = l.strip().split(','); fz = lambda x: 0.0 if x == 'null' else float(x); today[q[1]] = [fz(q[3]), fz(q[4]), fz(q[5]), fz(q[6]), fz(q[7])]
bz = lambda k, n, p: sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(int(k) + 1))

P('■ ナノガラス爪やすり（11/29 19:07〜・広告A の1本・日予算 6,500〔12/11 に 8,000→6,500〕）')
w1 = row('ナノガラス爪やすり', 'ナノガラス爪やすり', 'n', rng('2026-11-29', '2026-12-05'), '出して最初の7日 11/29〜12/05')
w2 = row('ナノガラス爪やすり', 'ナノガラス爪やすり', 'n', rng('2026-12-06', '2026-12-11'), 'そのあと 12/06〜12/11')
w7 = row('ナノガラス爪やすり', 'ナノガラス爪やすり', 'n', rng('2026-12-05', '2026-12-11'), '直近7日 12/05〜12/11')
al = row('ナノガラス爪やすり', 'ナノガラス爪やすり', 'n', rng('2026-11-29', '2026-12-11'), '出してから 11/29〜12/11')
P('  日ごと（広告費・個数・倍率｜印つきの来訪・カート・購入）:')
for d in rng('2026-12-04', '2026-12-11'):
    N, Q, K = W([d]); s = N.get('ナノガラス爪やすり', 0); k = K.get('ナノガラス爪やすり', 0); a = A([d], 'ナノガラス爪やすり'); f = FUN['n'].get(d, [0, 0, 0, 0])
    P(f"    {d[5:]}: {a:,.0f}円・{Q.get('ナノガラス爪やすり', 0)}個・{(s-k)/a:.2f}｜{f[0]}・{f[1]}・{f[3]}")
t = today['ナノガラス爪やすり']; f = FUN['n']['2026-12-12']
p = (al['f'][1]) / (al['f'][0]); pb = al['f'][3] / al['f'][0]
P(f"  12/12 途中（0時〜14:5x）: 広告費 {t[0]:,.0f}・{t[2]:.0f}クリック（1人 {t[0]/t[2]:.0f}円）・Meta のカート {t[3]:.0f}・印つきの来訪 {f[0]}・カート {f[1]}・購入 {f[3]}"
  f"｜出してからのカート率 {p:.1%} なら {f[0]} 来訪でカート 0 は {(1-p)**f[0]:.0%}・購入率 {pb:.2%} なら購入 0 は {(1-pb)**f[0]:.0%}")
P(f"  12/05 の9個の注文（#33440・30,447円）を1個の注文として数えると、最初の7日の倍率は 12/06 の記録で 1.42")
w5 = row('ナノガラス爪やすり', 'ナノガラス爪やすり', 'n', rng('2026-12-07', '2026-12-11'), '12/07〜12/11（12/14 朝の7日判定の窓の最初の5日）')
need = 1.25 * (w5['a'] + 2 * 6500) - w5['gp']
P(f"  12/07〜12/13 の7日で 1.25 に届くには、残り2日（日予算 6,500 どおり使うとして）で粗利があと {need:,.0f}円（1個の粗利 3,270円なら {need/3270:.1f}個）")
P('')
P('■ 快適マジックインソール v3（11/16〜・広告A の1本・動画は 8/11 からの同じ素材〔型 C1〕・日予算 6,500〔12/08 12,000→8,000・12/11 →6,500〕）')
i1 = row('快適マジックインソール', '快適マジックインソール v3', 'i', rng('2026-11-16', '2026-11-22'), '1週目 11/16〜22')
i2 = row('快適マジックインソール', '快適マジックインソール v3', 'i', rng('2026-11-23', '2026-11-29'), '2週目 11/23〜29')
i3 = row('快適マジックインソール', '快適マジックインソール v3', 'i', rng('2026-11-30', '2026-12-06'), '3週目 11/30〜12/06')
i4 = row('快適マジックインソール', '快適マジックインソール v3', 'i', rng('2026-12-07', '2026-12-11'), '4週目 12/07〜12/11')
i7 = row('快適マジックインソール', '快適マジックインソール v3', 'i', rng('2026-12-05', '2026-12-11'), '直近7日 12/05〜12/11')
t = today['快適マジックインソール v3']; f = FUN['i']['2026-12-12']
P(f"  12/12 途中（0時〜14:5x）: 広告費 {t[0]:,.0f}・{t[2]:.0f}クリック（1人 {t[0]/t[2]:.0f}円）・印つきの来訪 {f[0]}・カート {f[1]}・決済画面 {f[2]}・購入 {f[3]}")
# 1週目 → 4週目で、倍率の下がりをどこが作ったか（倍率 ＝ 残る粗利/クリック ÷ 1人呼ぶ値段）
r1 = i1['gp'] / i1['clk']; r4 = i4['gp'] / i4['clk']; c1 = i1['m']['cost'] / i1['clk']; c4 = i4['m']['cost'] / i4['clk']
r2 = i2['gp'] / i2['clk']; c2 = i2['m']['cost'] / i2['clk']
P(f"  2週目 → 4週目: 倍率 {i2['gp']/i2['a']:.2f} → {i4['gp']/i4['a']:.2f}（×{(i4['gp']/i4['a'])/(i2['gp']/i2['a']):.2f}）＝ 来た1人から残る粗利 {r2:.0f} → {r4:.0f}円（×{r4/r2:.2f}）÷ 1人呼ぶ値段 {c2:.0f} → {c4:.0f}円（×{c4/c2:.2f}）")
ctr2 = i2['clk'] / i2['m']['imp']; ctr4 = i4['clk'] / i4['m']['imp']; cpm2 = 1000 * i2['m']['cost'] / i2['m']['imp']; cpm4 = 1000 * i4['m']['cost'] / i4['m']['imp']
P(f"    1人呼ぶ値段の中身: 見せる値段 {cpm2:,.0f} → {cpm4:,.0f}円（×{cpm4/cpm2:.2f}）・クリック率 {ctr2:.2%} → {ctr4:.2%}（×{ctr4/ctr2:.2f}）")
p2 = i2['f'][3] / i2['f'][0]; n4 = i4['f'][0]; k4 = i4['f'][3]
P(f"    来た人の買い方: 印つきの来訪あたり購入 {p2:.2%}（2週目）→ {k4/n4:.2%}（4週目・{n4}来訪で {k4}件）＝2週目の割合なら {p2*n4:.1f}件 → {k4}件以下は {bz(k4, n4, p2):.1%}")
pc = (i1['f'][3] + i2['f'][3]) / (i1['f'][2] + i2['f'][2]); P(f"    決済画面からの完了: 1〜2週目 {pc:.0%}（{i1['f'][3]+i2['f'][3]}/{i1['f'][2]+i2['f'][2]}）→ 4週目 {i4['f'][3]}/{i4['f'][2]}＝{i4['f'][3]/i4['f'][2]:.0%}（1〜2週目の割合なら {i4['f'][3]}件以下 {bz(i4['f'][3], i4['f'][2], pc):.0%}）｜カートに入れる {(i1['f'][1]+i2['f'][1])/(i1['f'][0]+i2['f'][0]):.1%} → {i4['f'][1]/i4['f'][0]:.1%}")
# 新しい動画で届くか: 残る粗利が今のまま（直近7日）として、1.25・1.5 に要る1人呼ぶ値段とクリック率
r7 = i7['gp'] / i7['clk']; cpm7 = 1000 * i7['m']['cost'] / i7['m']['imp']; ctr7 = i7['clk'] / i7['m']['imp']
P(f"  新しい動画で届くか（直近7日の買い方・見せる値段のまま）: 残る粗利 {r7:.0f}円 → 倍率 1.0 に 1人 {r7:.0f}円以下・1.25 に {r7/1.25:.0f}円以下（クリック率 {cpm7/(r7/1.25)/10:.2f}%）・1.5 に {r7/1.5:.0f}円以下（{cpm7/(r7/1.5)/10:.2f}%）｜いま 1人 {i7['m']['cost']/i7['clk']:.0f}円・クリック率 {ctr7:.2%}")
ra = (i1['gp'] + i2['gp']) / (i1['clk'] + i2['clk'])
P(f"    買い方が 1〜2週目（残る粗利 {ra:.0f}円）に戻った場合: 1.25 に 1人 {ra/1.25:.0f}円以下（クリック率 {cpm7/(ra/1.25)/10:.2f}%）・1.5 に {ra/1.5:.0f}円以下（{cpm7/(ra/1.5)/10:.2f}%）")
# この動画の過去のクリック率（旧キャンペーンを含む・月ごと）
mo = collections.defaultdict(collections.Counter)
for (camp, d), c in V.items():
    if camp.startswith('快適マジックインソール'): mo[d[:7]].update(c)
P('  インソールの広告（全キャンペーン）の月ごとのクリック率・1人呼ぶ値段: ' + '・'.join(f"{k[5:]}月 {100*c['link_clicks']/c['imp']:.2f}%／{c['cost']/c['link_clicks']:.0f}円" for k, c in sorted(mo.items()) if c['imp'] > 20000))
open(HERE + 'nail_insole_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
