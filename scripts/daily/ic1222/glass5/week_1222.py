# -*- coding: utf-8 -*-
# 12/22 16時台 ユーザー「ガラスクリーナーが急落した理由を分析せよ」
# ① 商品ページに着いた人が買った割合を 9/7 から日ごとに。平日と土日で違うか（車の掃除＝休みの日の物か）
import json, math, datetime, collections, statistics as st
D = json.load(open('shop_pages_0907_1222_raw.json'))['data']
HOL = {'2026-09-21', '2026-09-22', '2026-09-23', '2026-10-12', '2026-11-03', '2026-11-23'}
def rows(k):
    r = {}
    for x in D[k]['tableData']['rows']:
        r[x['day']] = [int(x['sessions']), int(x['sessions_with_cart_additions']), int(x['sessions_that_reached_checkout']), int(x['sessions_that_completed_checkout'])]
    return r
out = []
def p(*a): out.append(' '.join(str(x) for x in a))
NAME = {'g': '伸縮ガラスクリーナー', 'w': 'ほかの車のページ（W固定スマホ車載ホルダー・ワイド水切りワイパー・2WAY防眩サンバイザー など）', 'n': 'ナノガラス脱毛パッド'}
def z2(a, b):
    p0 = (a[1]+b[1])/(a[0]+b[0]); se = math.sqrt(p0*(1-p0)*(1/a[0]+1/b[0])); return (a[1]/a[0]-b[1]/b[0])/se
for k in ('g', 'w', 'n'):
    R = rows(k); days = [d for d in R if '2026-09-10' <= d <= '2026-12-21' and d != '2026-12-14']
    def isoff(d): return datetime.date.fromisoformat(d).weekday() >= 5 or d in HOL
    a = [sum(R[d][0] for d in days if isoff(d)), sum(R[d][3] for d in days if isoff(d))]
    b = [sum(R[d][0] for d in days if not isoff(d)), sum(R[d][3] for d in days if not isoff(d))]
    p(f"■ {NAME[k]}（9/10〜12/21・12/14 を除く）")
    p(f"  休みの日 来訪 {a[0]:,}・買った {a[1]}・{a[1]/a[0]:.2%}／平日 {b[0]:,}・{b[1]}・{b[1]/b[0]:.2%}／比 ×{(a[1]/a[0])/(b[1]/b[0]):.2f}・z {z2(a,b):+.1f}")
    # カートに入れた
    a2 = [a[0], sum(R[d][1] for d in days if isoff(d))]; b2 = [b[0], sum(R[d][1] for d in days if not isoff(d))]
    p(f"  カートに入れた 休み {a2[1]/a2[0]:.2%}／平日 {b2[1]/b2[0]:.2%}・×{(a2[1]/a2[0])/(b2[1]/b2[0]):.2f}・z {z2(a2,b2):+.1f}")
    # 期間を分けて
    for s, e in (('2026-09-10', '2026-10-04'), ('2026-10-05', '2026-11-01'), ('2026-11-02', '2026-11-29'), ('2026-11-30', '2026-12-21')):
        dd = [d for d in days if s <= d <= e]
        A = [sum(R[d][0] for d in dd if isoff(d)), sum(R[d][3] for d in dd if isoff(d))]; B = [sum(R[d][0] for d in dd if not isoff(d)), sum(R[d][3] for d in dd if not isoff(d))]
        p(f"    {s[5:]}〜{e[5:]}: 休み {A[1]/A[0]:.2%}（{A[1]}/{A[0]}）・平日 {B[1]/B[0]:.2%}（{B[1]}/{B[0]}）・×{(A[1]/A[0])/(B[1]/B[0]):.2f}・z {z2(A,B):+.1f}")
    # 曜日ごと
    wd = collections.defaultdict(lambda: [0, 0])
    for d in days:
        i = datetime.date.fromisoformat(d).weekday(); wd[i][0] += R[d][0]; wd[i][1] += R[d][3]
    p('  曜日ごと: ' + '・'.join(f"{'月火水木金土日'[i]} {wd[i][1]/wd[i][0]:.2%}" for i in range(7)))
    # 日ごとのばらつき（週の割合を見込みに）
    chi = 0; n = 0
    wk = collections.defaultdict(lambda: [0, 0])
    for d in days:
        w = datetime.date.fromisoformat(d).isocalendar()[1]; wk[w][0] += R[d][0]; wk[w][1] += R[d][3]
    for d in days:
        w = datetime.date.fromisoformat(d).isocalendar()[1]; r = wk[w][1]/wk[w][0]; m = R[d][0]*r
        if m > 0: chi += (R[d][3]-m)**2/(m*(1-r)); n += 1
    dof = n-len(wk)
    p(f"  日ごとのばらつき ÷ 数の少なさだけのばらつき: {math.sqrt(chi/dof):.2f}倍（{n}日）")
    p('')
# 伸縮ガラスクリーナー: 週ごと
R = rows('g'); p('■ 伸縮ガラスクリーナーのページ・週ごと（来訪/日・カートに入れた・買った・来た100人の購入）')
wk = collections.OrderedDict()
for d in sorted(R):
    dt = datetime.date.fromisoformat(d); m = (dt-datetime.timedelta(days=dt.weekday())).isoformat()
    wk.setdefault(m, [0, 0, 0, 0, 0]); 
    for i in range(4): wk[m][i] += R[d][i]
    wk[m][4] += 1
for m, v in wk.items(): p(f"  {m[5:]}〜 来訪 {v[0]/v[4]:.0f}/日・カート {v[1]/v[0]:.1%}・決済画面→購入 {v[3]/max(1,v[2]):.0%}・買った {v[3]}（{v[3]/v[4]:.1f}/日）・{100*v[3]/v[0]:.2f}件")
# 2日ずつの窓で、12/21〜22 と同じくらい低かった窓
p('\n■ 2日ずつの窓（直前14日の割合から見込んだ件数 ↔ 実際）')
ds = sorted(R); 
def le(k, m): return sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
low = []
for i in range(16, len(ds)):
    prev = ds[i-15:i-1]; r = sum(R[d][3] for d in prev)/sum(R[d][0] for d in prev)
    v = R[ds[i-1]][0]+R[ds[i]][0]; k = R[ds[i-1]][3]+R[ds[i]][3]; m = v*r
    low.append((le(k, m), ds[i-1], ds[i], v, k, m))
low.sort()
for q, a, b, v, k, m in low[:10]: p(f"  {a[5:]}〜{b[5:]}: 来訪 {v}・買った {k}（見込み {m:.1f}）・この数以下 {q:.1%}")
p(f"  窓の数 {len(low)}")
open('week_1222.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
