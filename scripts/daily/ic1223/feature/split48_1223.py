# -*- coding: utf-8 -*-
"""12/23 17時台 ユーザー「呼ぶ値段が高いのは CPM の影響か？クリック率はそこまで？」
続いている12商品: 最初の14日 → 12/09〜22 の1人呼ぶ値段の上がりを、見せる値段と押す人に分ける（対数で割り振り）"""
import re, math, statistics as st
L=[]
for l in open('/home/user/LOOana/scripts/daily/ic1223/feature/life_1223.txt',encoding='utf-8'):
    c=l.strip().split('｜')
    if len(c)!=8 or c[0]=='商品': continue
    n=lambda s:[float(x.replace(',','')) for x in re.findall(r'[\d,.]+',s.split('（')[0])]
    p,m,v=n(c[2]),n(c[3]),n(c[4])
    # 押す人は丸めてあるので、見せる値段÷呼ぶ値段から戻す
    a=m[0]/v[0]; b=m[1]/v[1]; tot=math.log(v[1]/v[0]); L.append((c[0],v[0],v[1],m[1]/m[0],b/a,math.log(m[1]/m[0]),-math.log(b/a),tot))
out=[]; P=lambda s:(print(s),out.append(s))
P('商品｜1人呼ぶ値段｜見せる値段（CPM）｜押す人（CTR）｜上がった分のうち CPM')
for x in sorted(L,key=lambda x:-x[7]):
    sh=f'{x[5]/x[7]:.0%}' if x[7]>math.log(1.1) else '—'
    P(f'{x[0]}｜{x[1]:.0f}→{x[2]:.0f}円（×{x[2]/x[1]:.2f}）｜×{x[3]:.2f}｜×{x[4]:.2f}｜{sh}')
up=[x for x in L if x[7]>math.log(1.1)]
P(f'1割以上上がった {len(up)}本の平均: 上がった分のうち CPM {sum(x[5] for x in up)/sum(x[7] for x in up):.0%}・CTR {sum(x[6] for x in up)/sum(x[7] for x in up):.0%}')
P('CTR が主: '+'・'.join(x[0] for x in up if x[5]/x[7]<.4)); P('CPM が主: '+'・'.join(x[0] for x in up if x[5]/x[7]>.6)); P('半々: '+'・'.join(x[0] for x in up if .4<=x[5]/x[7]<=.6))
open('/home/user/LOOana/scripts/daily/ic1223/feature/split48_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
