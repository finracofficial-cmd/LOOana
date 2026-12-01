# -*- coding: utf-8 -*-
"""12/02 02時台 ユーザー「クリアビュー動画たすってなんで？／ガラスクリーナーどうすればいい？広告費高すぎる？／マルチクリーナーはなんで割合下がってるのかな？／全体の効率を上げて利益率30%にするためには？」
入力: meta_adset_3camp_1102_1201_raw.json（Meta 広告セット×日）・meta_4in1_agegender_1117_1201_raw.json・lp_4in1_*_raw.json（Shopify）・data/daily（w1201.py 経由）・o1201/ad_level_1026_1201.txt"""
import io, contextlib, json, os, math, collections, statistics as st
W = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(W + '../../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1201.py').read(), g)
A, ALLD, agg, WIN, ACCT = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT']
def tot(days, key):
    WIN[key] = days; N, DC, Q, K = agg(days, key); return N, Q, K
z = lambda x: 0.0 if x in ('null', '') else float(x)
def mrows(f): return [l.strip().split(',') for l in json.load(open(W + f))['data']['data'].split('\n')[1:] if l.strip()]
ple = lambda k, l: sum(math.exp(-l + i * math.log(l) - math.lgamma(i + 1)) for i in range(k + 1))
def binle(k, n, p): return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
out = []
def P(s=''): print(s); out.append(s)
M = collections.defaultdict(lambda: [0.0] * 6)   # (camp, adset, date) -> cost, imp, clk, lpv, atc, pur
for r in mrows('meta_adset_3camp_1102_1201_raw.json'):
    M[(r[1], r[2], r[0])] = [z(x) for x in r[3:9]]
def msum(camp, days, adset=None):
    t = [0.0] * 6
    for (c, a, d), v in M.items():
        if c == camp and d in days and (adset is None or a == adset):
            for i in range(6): t[i] += v[i]
    return t
day1 = lambda n, d: (lambda N, Q, K: (N.get(n, 0), K.get(n, 0), Q.get(n, 0)))(*tot([d], 'q' + d))
# ===== ① レインガードフィルム v2 =====
P('■ ① クリアビューレインガードフィルム v2（11/23 16時〜）: 日別の CPM・クリック率・クリック1回・倍率（広告は B の1本だけ）')
FD = [d for d in ALLD if d >= '2026-11-23']
for d in FD:
    c, i, k, lpv, atc, pu = msum('クリアビューレインガードフィルムv2', [d]); s, kk, q = day1('クリアビューレインガードフィルム', d)
    P(f"  {d[5:]}: 広告費 {c:,.0f}・CPM {c/i*1000:,.0f}・クリック {k:.0f}（クリック率 {k/i:.2%}・クリック1回 {c/k:.0f}円）・{q}個・倍率 {(s-kk)/c:.2f}")
f1 = [d for d in FD if d <= '2026-11-28']; f2 = [d for d in FD if d >= '2026-11-29']
for lab, ds in (('最初の6日 11/23〜28', f1), ('直近3日 11/29〜12/01', f2)):
    c, i, k, *_ = msum('クリアビューレインガードフィルムv2', ds); N, Q, K = tot(ds, 'f' + ds[0]); s = N.get('クリアビューレインガードフィルム', 0); kk = K.get('クリアビューレインガードフィルム', 0)
    P(f"  {lab}: CPM {c/i*1000:,.0f}・クリック率 {k/i:.2%}・クリック1回 {c/k:.0f}円・クリック1回の粗利 {(s-kk)/k:.0f}円・倍率 {(s-kk)/c:.2f}")
# ===== ② 伸縮ガラスクリーナー =====
P('')
P('■ ② 伸縮ガラスクリーナー: 日別の広告費と倍率（30日 11/2〜12/01・広告セット2つの合計）')
GD = ALLD[-30:]; rows = []
for d in GD:
    s, kk, q = day1('伸縮ガラスクリーナー', d); a = A([d], '伸縮ガラスクリーナー'); c, i, k, *_ = msum('伸縮ガラスクリーナー', [d])
    rows.append((d, a, (s - kk) / a, s - kk - a, c / k if k else 0, q, (s - kk) / k if k else 0))
srt = sorted(rows, key=lambda r: r[1]); half = len(srt) // 2
for lab, L in (('広告費の少ない15日', srt[:half]), ('広告費の多い15日', srt[half:])):
    a = sum(r[1] for r in L); gp = sum(r[2] * r[1] for r in L)
    P(f"  {lab}: 広告費 {min(r[1] for r in L):,.0f}〜{max(r[1] for r in L):,.0f}（平均 {a/len(L):,.0f}/日）・倍率 {gp/a:.2f}・利益 {sum(r[3] for r in L)/len(L):+,.0f}/日")
xs = [r[1] for r in rows]; ys = [r[2] for r in rows]; mx, my = st.mean(xs), st.mean(ys)
cor = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
xs2 = [r[4] for r in rows]; m2 = st.mean(xs2)
cor2 = sum((x - m2) * (y - my) for x, y in zip(xs2, ys)) / math.sqrt(sum((x - m2) ** 2 for x in xs2) * sum((y - my) ** 2 for y in ys))
xs3 = [r[6] for r in rows]; m3 = st.mean(xs3)
cor3 = sum((x - m3) * (y - my) for x, y in zip(xs3, ys)) / math.sqrt(sum((x - m3) ** 2 for x in xs3) * sum((y - my) ** 2 for y in ys))
P(f"  30日の相関: 広告費 ↔ 倍率 {cor:+.2f}・クリック1回の値段 ↔ 倍率 {cor2:+.2f}・クリック1回の粗利 ↔ 倍率 {cor3:+.2f}")
P('  直近10日: ' + '・'.join(f"{r[0][5:]} {r[1]:,.0f}円 {r[2]:.2f}（クリック1回 {r[4]:.0f}円・{r[5]}個）" for r in rows[-10:]))
for lab, ds in (('11/2〜15', [d for d in GD if d <= '2026-11-15']), ('11/16〜24', [d for d in GD if '2026-11-16' <= d <= '2026-11-24']), ('11/25〜12/01', [d for d in GD if d >= '2026-11-25'])):
    for ad in ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'):
        c, i, k, lpv, atc, pu = msum('伸縮ガラスクリーナー', ds, ad)
        P(f"  {lab} 広告セット「{ad}」: 広告費 {c/len(ds):,.0f}/日・CPM {c/i*1000:,.0f}・クリック率 {k/i:.2%}・クリック1回 {c/k:.0f}円・購入（Meta）{pu:.0f}（広告費1万円あたり {pu/c*10000:.2f}）・カート（Meta）÷クリック {atc/k:.1%}")
    N, Q, K = tot(ds, 'g' + ds[0]); s = N.get('伸縮ガラスクリーナー', 0); kk = K.get('伸縮ガラスクリーナー', 0); a = A(ds, '伸縮ガラスクリーナー'); c, i, k, *_ = msum('伸縮ガラスクリーナー', ds)
    P(f"  {lab} 合計: 倍率 {(s-kk)/a:.2f}・利益 {(s-kk-a)/len(ds):+,.0f}/日・クリック1回の粗利 {(s-kk)/k:.0f}円・クリック1回 {c/k:.0f}円")
# ===== ③ 4-in-1 =====
P('')
P('■ ③ 4-in-1マルチクリーナー: 商品ページ（portable-small-wireless-mini-dust-blower）に着いた来訪のカート率（日別 11/10〜12/01）')
LD = json.load(open(W + 'lp_4in1_daily_1110_1201_raw.json'))['rows']
S_ = sum(int(r[1]) for r in LD[:-1]); C_ = sum(int(r[2]) for r in LD[:-1]); p0 = C_ / S_
P('  ' + '・'.join(f"{r[0][5:]} {int(r[2])}/{int(r[1])}={int(r[2])/int(r[1]):.1%}" for r in LD))
low = sorted(LD[:-1], key=lambda r: int(r[2]) / int(r[1]))[:3]
s1, c1 = int(LD[-1][1]), int(LD[-1][2])
P(f"  11/10〜11/30 の21日: {C_}/{S_}＝{p0:.2%}。12/01 は {c1}/{s1}＝{c1/s1:.1%}・その割合なら見込み {s1*p0:.1f}・{c1}以下 {binle(c1, s1, p0):.1%}。21日で低かった日: " + '・'.join(f"{r[0][5:]} {int(r[2])/int(r[1]):.1%}" for r in low))
# 日ごとのばらつきが数の少なさで説明できるか（カイ二乗）
chi = sum((int(r[2]) - int(r[1]) * p0) ** 2 / (int(r[1]) * p0 * (1 - p0)) for r in LD[:-1])
P(f"  21日のばらつき: カイ二乗 {chi:.1f}（自由度 20・数の少なさだけなら 20 前後）")
nxt = {LD[i][0]: LD[i + 1] for i in range(len(LD) - 1)}
P('  低かった日の翌日: ' + '・'.join(f"{r[0][5:]} → {int(nxt[r[0]][2])/int(nxt[r[0]][1]):.1%}" for r in low))
for f, lab in (('lp_4in1_src_1201_raw.json', '12/01'), ('lp_4in1_src_1124_1201_raw.json', '11/24〜12/01（12/01 を含む）')):
    rr = json.load(open(W + f))['rows']
    P(f"  入口×端末 {lab}: " + '・'.join(f"{r[0]}/{r[1]} 来訪 {r[2]}・カート {r[3]}（{int(r[3])/int(r[2]):.1%}）" for r in rr if int(r[2]) >= 20))
AG = collections.defaultdict(lambda: [0.0] * 6)
for r in mrows('meta_4in1_agegender_1117_1201_raw.json'):
    if r[2] not in ('male', 'female'): continue
    key = ('12/01' if r[0] == '2026-12-01' else ('前7日' if r[0] >= '2026-11-24' else 'それより前'), r[2] + ' ' + r[1])
    for i, x in enumerate(r[3:9]): AG[key][i] += z(x)
segs = sorted({k[1] for k in AG})
P('  Meta 性別×年代のクリックの割合と カート（Meta）÷クリック: 12/01 ↔ 前7日（11/24〜30）')
tk = {p: sum(AG[(p, s)][2] for s in segs) for p in ('12/01', '前7日')}
ta = {p: sum(AG[(p, s)][4] for s in segs) for p in ('12/01', '前7日')}
for s in sorted(segs, key=lambda s: -AG[('前7日', s)][2]):
    a1, a7 = AG[('12/01', s)], AG[('前7日', s)]
    if a7[2] < 30: continue
    P(f"    {s}: クリックの割合 {a1[2]/tk['12/01']:.0%}（{a7[2]/tk['前7日']:.0%}）・カート÷クリック {a1[4]/a1[2] if a1[2] else 0:.1%}（{a7[4]/a7[2]:.1%}）")
# 前7日の区分ごとのカート÷クリックを 12/01 のクリックの顔ぶれに当てた見込み
exp = sum(AG[('12/01', s)][2] * (AG[('前7日', s)][4] / AG[('前7日', s)][2] if AG[('前7日', s)][2] else 0) for s in segs)
P(f"  カート（Meta）: 12/01 {ta['12/01']:.0f}・前7日の区分ごとの割合を 12/01 のクリックの顔ぶれに当てた見込み {exp:.1f}（顔ぶれを変えない見込み {tk['12/01']*ta['前7日']/tk['前7日']:.1f}）")
# ===== ④ 利益率 30% =====
P('')
P('■ ④ 利益率 30% に要るもの（7日 11/25〜12/01）')
D7 = ALLD[-7:]; N7, Q7, K7 = tot(D7, 'z7'); s = sum(N7.values()); k = sum(K7.values()); a = ACCT(D7); gm = (s - k) / s
need = 1 / (1 - 0.30 / gm)
P(f"  売上 {s:,}・原価 {k:,}（粗利率 {gm:.1%}）・広告費 {a:,.0f}・利益 {s-k-a:+,.0f}（{(s-k-a)/s:.1%}）・倍率 {(s-k)/a:.2f} → 30% に要る倍率 {need:.2f}（広告費は売上の {(1-0.30/gm)*gm:.1%} まで＝今は {a/s:.1%}）")
p30 = s * 0.30; P(f"  今の売上のまま 30% なら 利益 {p30/7:,.0f}/日（今 {(s-k-a)/7:,.0f}/日）＝広告費を {(s-k-p30)/7:,.0f}/日まで（今 {a/7:,.0f}/日）")
OUT = json.load(open('scripts/daily/o1201/an1202_out.json'))
lo = [o['n'] for o in OUT if o['m7'] is not None and o['m7'] < 1.25]
sl = sum(N7.get(n, 0) for n in lo); kl = sum(K7.get(n, 0) for n in lo); al = sum(A(D7, n) for n in lo)
P(f"  7日の倍率 1.25 未満の {len(lo)}本（{'・'.join(lo)}）を除くと: 利益 {(s-k-a)-(sl-kl-al):+,.0f}（{((s-k-a)-(sl-kl-al))/(s-sl):.1%}）・倍率 {((s-sl)-(k-kl))/(a-al):.2f}")
# クリック1回の値段（同じキャンペーンどうし）を 11/18〜24 の水準に戻した場合
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open('scripts/daily/o1201/ad_level_1026_1201.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[c][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
num = den = 0.0
for c in R:
    p = [sum(R[c][d][i] for d in R[c] if '2026-11-18' <= d <= '2026-11-24') for i in range(3)]; q = [sum(R[c][d][i] for d in R[c] if d in D7) for i in range(3)]
    if p[2] < 100 or q[2] < 100: continue
    num += q[0]; den += q[2] * p[0] / p[2]
P(f"  同じキャンペーンどうしのクリック1回: 7日の広告費 ÷ 11/18〜24 の値段で買えた場合の広告費 ＝ {num/den:.3f}倍 → その値段なら 倍率 {(s-k)/a*num/den:.2f}・利益率 {gm*(1-1/((s-k)/a*num/den)):.1%}（同じクリック数・同じ買われ方として）")
D7b = [d for d in ALLD if '2026-11-18' <= d <= '2026-11-24']; Nb, Qb, Kb = tot(D7b, 'zb'); sb = sum(Nb.values()); kb = sum(Kb.values()); ab = ACCT(D7b)
P(f"  参考 11/18〜24 の実際: 倍率 {(sb-kb)/ab:.2f}・利益率 {(sb-kb-ab)/sb:.1%}")
for n_, rr in (('当たり1本＝最初の14日の平均（11/25 の計算）', None),): pass
open(W + 'q_1202.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
