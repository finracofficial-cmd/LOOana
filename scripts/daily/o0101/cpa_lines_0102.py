# -*- coding: utf-8 -*-
"""商品ごとのCPAの線（7日）: 赤字線＝1件の粗利／20%／25%（上げる線）と実際。広告だけ(印つき)の12/31・1/1の利益も"""
src=open('scripts/daily/o0101/perf_0102.py',encoding='utf-8').read().split("p('\\n■ カタログ 7日")[0]
ns={}; import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(src,ns)
P,AD,DS,ps=ns['P'],ns['AD'],ns['DS'],ns['ps']; O,A,N,live=ns['O'],ns['A'],ns['N'],ns['live']
L=[]
for t in ps:
    o,_,s,g=[sum(P[d,t][i] for d in DS) for i in range(4)]; a=sum(AD[d,t] for d in DS)
    d1,d0='2027-01-01','2026-12-31'; m=lambda d:P[d,t][3]/AD[d,t] if AD[d,t] else 0
    L.append(f'{t} 実際{a/o:.0f} 赤字線{g/o:.0f} 20%線{(g-.2*s)/o:.0f} 25%線{(g-.25*s)/o:.0f} 30%線{(g-.3*s)/o:.0f} 7日率{(g-a)/s:.0%} 倍率1/1 {m(d1):.2f} 12/31 {m(d0):.2f} 通算{g/a:.2f}')
for i in live: L.append(' '.join(N[i])+' 印つき利益 12/31 %+.0f 1/1 %+.0f'%tuple(O[d,i][2]-A[d,i][0] for d in ('2026-12-31','2027-01-01')))
print('\n'.join(L)); open('scripts/daily/o0101/cpa_lines_0102.txt','w',encoding='utf-8').write('\n'.join(L)+'\n')
