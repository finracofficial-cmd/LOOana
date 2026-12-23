# -*- coding: utf-8 -*-
"""いま（12/09〜22）売れている商品・売れなくなった商品: その商品の「最初の14日」→「いまの14日」で何が変わったか（押す人・来た100人の個数・呼ぶ値段）"""
import contextlib, io
exec(open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/base_1223.py', encoding='utf-8').read())
rows, meta, tot, ALLD, A = W['rows'], W['meta'], W['tot'], W['ALLD'], W['A']
out=[]; P=lambda s: (print(s), out.append(s))
now=[d for d in ALLD if '2026-12-09'<=d<='2026-12-22' and d!='2026-12-14']
P('商品｜最初の配信｜1,000回で押す人 最初14日→いま｜見せる値段｜1人呼ぶ値段｜来た100人の個数｜来た1人から残る粗利｜倍率')
L=[]
for r in rows:
    if not r['first']: continue
    dd=[d for d in ALLD if d>=r['first']][:14]; x=r['x']
    a=meta(x,set(dd)); b=meta(x,set(now))
    if a[2]<100 or b[2]<100 or r['first']>='2026-12-09': continue
    f=lambda ds,m:(lambda N,DC,Q,K:(m[2]/m[1]*1000,m[0]/m[1]*1000,m[0]/m[2],Q.get(x,0)/m[2]*100,(N.get(x,0)-K.get(x,0))/m[2],(N.get(x,0)-K.get(x,0))/A(ds,x)))(*tot(ds))
    L.append((r,f(dd,a),f(now,b)))
for r,a,b in sorted(L,key=lambda t:-t[2][5]):
    P(f"{r['x']}｜{r['first'][5:]}｜{a[0]:.0f}→{b[0]:.0f}人（×{b[0]/a[0]:.2f}）｜{a[1]:,.0f}→{b[1]:,.0f}円（×{b[1]/a[1]:.2f}）｜{a[2]:.0f}→{b[2]:.0f}円｜{a[3]:.1f}→{b[3]:.1f}個（×{b[3]/a[3]:.2f}）｜{a[4]:.0f}→{b[4]:.0f}円｜{a[5]:.2f}→{b[5]:.2f}")
import statistics as st
for n,i in (('押す人',0),('見せる値段',1),('1人呼ぶ値段',2),('来た100人の個数',3),('残る粗利',4),('倍率',5)): P(f'真ん中の変化 {n}: ×{st.median(b[i]/a[i] for _,a,b in L):.2f}')
open('/home/user/LOOana/scripts/daily/ic1223/feature/life_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
