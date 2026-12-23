# -*- coding: utf-8 -*-
"""12/23 11時台 ユーザー「土日はかなりよくて今日はかなり悪い。そんな数日でカートに入れる割合かわる？届いてる層がちがう？クリスマス前日でみんな買った？サイトの不評？」"""
import json, math, datetime, collections, statistics as st
out = []; P = lambda s='': out.append(s)
le = lambda k, m: sum(math.exp(-m + i*math.log(m) - math.lgamma(i+1)) for i in range(k+1)) if m > 0 else 1.0
HOL = {'2026-10-12', '2026-11-03', '2026-11-23'}; DROP = {'2026-12-14'}; TD = '2026-12-23'
wd = lambda d: datetime.date.fromisoformat(d).weekday()
F = json.load(open('../whybuy/shop_funnel_h10_raw.json', encoding='utf-8'))['data']['t']['tableData']['rows']
M = {r['day']: (int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout'])) for r in F}
D = {r['day']: (int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout']))
     for r in json.load(open('../cartwhy/shop_daily_raw.json', encoding='utf-8'))['data']['tot']['tableData']['rows']}
rate = lambda X, ds, i=1: sum(X[d][i] for d in ds)/sum(X[d][0] for d in ds)
add = lambda d, n: (datetime.date.fromisoformat(d)+datetime.timedelta(n)).isoformat()
P('① 数日でこれくらい動くことはあるか（カートに入れた割合）')
for lbl, X in (('0〜10時台', M), ('終日', D)):
    P(f' {lbl}: 土日 → 次の 月・火・水')
    for s in sorted(d for d in X if wd(d) == 5):
        we = [d for d in (s, add(s, 1)) if d in X and d not in DROP]
        nx = [d for d in (add(s, 2), add(s, 3), add(s, 4)) if d in X and d not in DROP and d not in HOL and (X is M or d < TD)]
        if not we or not nx: continue
        a = rate(X, we); each = [X[d][1]/X[d][0] for d in nx]
        P(f"  {s[5:]}〜 土日 {a:.2%} → " + '・'.join(f"{d[5:]} {e:.2%}（×{e/a:.2f}）" for d, e in zip(nx, each)))
days = sorted(d for d in M if d not in DROP and d != TD)
v = [M[d][1]/M[d][0] for d in days]; n = [M[d][0] for d in days]; p = sum(M[d][1] for d in days)/sum(n)
exp_sd = math.sqrt(st.mean([p*(1-p)/x for x in n]))
P(f"  0〜10時台の82日: 平均 {p:.2%}・日ごとのばらつき ±{st.pstdev(v):.2%} ↔ 人数の少なさだけで出るばらつき ±{exp_sd:.2%}（比 {st.pstdev(v)/exp_sd:.2f}）")
rec = [d for d in days if d >= '2026-11-16']; pr = rate(M, rec); ex = M[TD][0]*pr
P(f"  今日 {M[TD][0]}人 × 11/16〜の割合 {pr:.2%} ＝ {ex:.1f} → {M[TD][1]}人（この数以下 {le(M[TD][1], ex):.1%}）")
ch = [(d, (M[d][1]/M[d][0])/(M[add(d,-1)][1]/M[add(d,-1)][0])) for d in days if add(d,-1) in M and add(d,-1) not in DROP]
r = sorted(x for _, x in ch); P(f"  前の日の朝との比: 真ん中 ×{st.median(r):.2f}・上下1割を除いて ×{r[len(r)//10]:.2f}〜×{r[-len(r)//10]:.2f}・最小 ×{r[0]:.2f}・今日 ×{(M[TD][1]/M[TD][0])/(M['2026-12-22'][1]/M['2026-12-22'][0]):.2f}")
P(); P('② 届いた層（Meta のリンクのクリック。今日は11時ごろまで・ほかは終日）')
def tab(fn, k):
    t = json.load(open(fn, encoding='utf-8'))['data']['data'].splitlines()[1:]; R = []
    for l in t:
        c = [x.strip() for x in l.split(',')]
        if len(c) < k+4: continue
        R.append((c[0], tuple(c[1:k]), *[float(x) if x != 'null' else 0 for x in c[k:k+5]]))
    return R
AG = tab('meta_agegender_1215_1223_raw.json', 3); PL = tab('meta_place_1215_1223_raw.json', 3)
WE = ['2026-12-19', '2026-12-20']; WK = ['2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18', '2026-12-21', '2026-12-22']; ALL = WE + WK
def share(R, ds, f, i=4):
    a = collections.Counter()
    for r in R:
        if r[0] in ds: a[f(r[1])] += r[i]
    s = sum(a.values()); return {k: x/s for k, x in a.items()}
ages = ['18-24', '25-34', '35-44', '45-54', '55-64', '65+']
for lbl, f, ks in (('年代', lambda k: k[0], ages), ('性別', lambda k: k[1], ['female', 'male'])):
    for g, ds in (('土日 12/19〜20', WE), ('平日 12/15〜22', WK), ('今日', [TD])):
        s = share(AG, ds, f); P(f"  {lbl}｜{g}｜" + '・'.join(f"{k} {s.get(k,0):.0%}" for k in ks))
PN = {('instagram','instagram_reels'):'Instagram リール', ('instagram','feed'):'Instagram フィード', ('instagram','instagram_stories'):'Instagram ストーリーズ', ('facebook','feed'):'Facebook フィード', ('facebook','facebook_reels'):'Facebook リール', ('threads','threads_feed'):'Threads'}
pf = lambda k: PN.get(k, 'ほか')
for g, ds in (('土日 12/19〜20', WE), ('平日 12/15〜22', WK), ('今日', [TD])):
    s = share(PL, ds, pf); P(f"  表示場所｜{g}｜" + '・'.join(f"{k} {s.get(k,0):.0%}" for k in list(PN.values())+['ほか']))
def mix(R, f, lbl):
    c = collections.Counter(); a = collections.Counter(); b = collections.Counter()
    for r in R:
        if r[0] in ALL: c[f(r[1])] += r[4]; a[f(r[1])] += r[5]; b[f(r[1])] += r[6]
    res = {}
    for g, ds in (('土日', WE), ('今日', [TD])):
        s = share(R, ds, f); res[g] = (sum(x*(a[k]/c[k] if c[k] else 0) for k, x in s.items()), sum(x*(b[k]/c[k] if c[k] else 0) for k, x in s.items()))
        n = sum(r[4] for r in R if r[0] in ds); ca = sum(r[5] for r in R if r[0] in ds); pu = sum(r[6] for r in R if r[0] in ds)
        P(f"  {lbl}｜{g}: 届いた層から見込むカート÷クリック {res[g][0]:.2%} → 実際 {ca/n:.2%}（{ca:.0f}/{n:.0f}）｜購入 見込み {res[g][1]:.2%} → 実際 {pu/n:.2%}（{pu:.0f}）")
    P(f"   層が変わった分: カート ×{res['今日'][0]/res['土日'][0]:.2f}・購入 ×{res['今日'][1]/res['土日'][1]:.2f}")
mix(AG, lambda k: k, '年代×性別'); mix(PL, pf, '表示場所')
P(); P('③ 行き先のページ（0〜10時台・Shopify）')
J = json.load(open('shop_h_lp_rt_raw.json', encoding='utf-8'))['data']; L = J['p']['tableData']['rows']
key = lambda p: (p or '')[:40]
T = collections.defaultdict(lambda: collections.Counter()); C = collections.Counter(); N = collections.Counter()
for r in L:
    d, k = r['day'], key(r['landing_page_path']); T[d][k] += int(r['sessions'])
    if d != TD: N[k] += int(r['sessions']); C[k] += int(r['sessions_with_cart_additions'])
base = sum(C.values())/sum(N.values())
def ex2(ds):
    n = sum(sum(T[d].values()) for d in ds); return sum(T[d][k]*(C[k]/N[k] if N[k] >= 40 else base) for d in ds for k in T[d])/n
a, b = ex2(WE), ex2([TD]); P(f"  行き先から見込むカートの割合: 土日 {a:.2%} → 今日 {b:.2%}（×{b/a:.2f}）｜実際 土日 {rate(M, WE):.2%} → 今日 {M[TD][1]/M[TD][0]:.2%}（×{M[TD][1]/M[TD][0]/rate(M, WE):.2f}）")
P(); P('④ 不評の跡')
E = json.load(open('shop_nr_ret_src_raw.json', encoding='utf-8'))['data']
rt = {r['day']: (int(r['orders']), float(r['gross_sales']), -float(r['returns'])) for r in E['ret']['tableData']['rows']}
for lbl, a0, b0 in (('11/20〜12/04', '2026-11-20', '2026-12-04'), ('12/05〜12/22', '2026-12-05', '2026-12-22')):
    x = [rt[d] for d in rt if a0 <= d <= b0]; P(f"  返品 {lbl}: {sum(y[2] for y in x):,.0f}円／売上 {sum(y[1] for y in x):,.0f}円＝{sum(y[2] for y in x)/sum(y[1] for y in x):.2%}")
nr = collections.defaultdict(dict)
for r in E['nr']['tableData']['rows']: nr[r['day']][r['new_or_returning_customer']] = int(r['orders'])
for lbl, a0, b0 in (('11/20〜12/11', '2026-11-20', '2026-12-11'), ('12/12〜12/18', '2026-12-12', '2026-12-18'), ('12/19〜12/22', '2026-12-19', '2026-12-22')):
    x = [nr[d] for d in nr if a0 <= d <= b0]; q = sum(y.get('Returning', 0) for y in x); t = sum(sum(y.values()) for y in x); P(f"  前にも買った人の注文 {lbl}: {q}/{t}＝{q/t:.1%}")
com = dict(zip([f'2026-12-{i:02d}' for i in range(1, 24)], [1,0,1,0,0,2,1,1,2,0,0,1,0,0,0,1,1,3,0,0,1,3,0]))
P(f"  広告へのコメント（Meta・数だけ。中身は見ていない）: 12/01〜12/14 {sum(v for k, v in com.items() if k <= '2026-12-14')}件・12/15〜12/23 {sum(v for k, v in com.items() if k > '2026-12-14')}件")
open('swing3_1223.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
