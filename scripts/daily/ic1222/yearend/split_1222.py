# 1人呼ぶ値段の上がり（11/06〜12 → 12/15〜21）を、同じ広告の値上がり（相場）と、お金の行き先が変わった分に分ける
import csv, collections, math
c=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0,0]))
W={'前':('2026-11-06','2026-11-12'),'後':('2026-12-15','2026-12-21')}
for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')):
    for w,(a,b) in W.items():
        if a<=r['date']<=b:
            for k in ((r['campaign'],r['adset']),'全部'):
                x=c[w][k]; x[0]+=float(r['cost']); x[1]+=int(r['imp']); x[2]+=int(r['link_clicks'])
out=[]
f=lambda x:(x[0]/x[1]*1000,x[2]/x[1]*1000,x[0]/x[2])
A,B=c['前']['全部'],c['後']['全部']; a,b=f(A),f(B)
out.append(f'アカウント 11/06〜12 → 12/15〜21: 見せる値段 {a[0]:,.0f} → {b[0]:,.0f}円（×{b[0]/a[0]:.2f}）・1,000回で押す人 {a[1]:.1f} → {b[1]:.1f}人（×{b[1]/a[1]:.2f}）・1人呼ぶ値段 {a[2]:.1f} → {b[2]:.1f}円（×{b[2]/a[2]:.2f}）')
K=[k for k in c['後'] if k!='全部' and k in c['前'] and c['前'][k][2]>=100 and c['後'][k][2]>=50]
cost=sum(c['後'][k][0] for k in K); base_cpm=sum(c['後'][k][1]*c['前'][k][0]/c['前'][k][1] for k in K); clk=sum(c['後'][k][2] for k in K); base_clk=sum(c['後'][k][1]*c['前'][k][2]/c['前'][k][1] for k in K)
i,j=cost/base_cpm, clk/base_clk
out.append(f'同じ広告セット {len(K)}本（後の広告費の {cost/B[0]:.0%}）: 見せる値段 ×{i:.2f}・押す人 ×{j:.2f}・1人呼ぶ値段 ×{i/j:.2f}')
for k in sorted(K,key=lambda k:-c['後'][k][0]):
    p,q=f(c['前'][k]),f(c['後'][k]); out.append(f'  {k[1]}: 見せる値段 {p[0]:,.0f} → {q[0]:,.0f}円（×{q[0]/p[0]:.2f}）・押す人 ×{q[1]/p[1]:.2f}・1人呼ぶ値段 {p[2]:.0f} → {q[2]:.0f}円')
T=-57271; s=math.log(b[0]/a[0])/math.log(b[2]/a[2])
out.append(f'利益への影響（h17 の計算 1人呼ぶ値段の分 {T:,}円/日）のうち 見せる値段の分 {s:.0%}＝約 {T*s:,.0f}円/日・押す人の分 {1-s:.0%}＝約 {T*(1-s):,.0f}円/日')
clicks=B[2]/7; out.append(f'見せる値段だけ 11/06〜12 に戻ると（押す人・買う割合・広告費は 12/15〜21 のまま）1人呼ぶ値段 {b[2]*a[0]/b[0]:.0f}円・倍率 {1.35*b[0]/a[0]:.2f}・利益 約 {(1.35*b[0]/a[0]-1)*B[0]/7:,.0f}円/日（いま 倍率 1.35・56,212円）')
open('scripts/daily/ic1222/yearend/split_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
