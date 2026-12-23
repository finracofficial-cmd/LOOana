# -*- coding: utf-8 -*-
# 不足したカートを3つに割り振る（来訪×ふだんの割合 → 実際）・美容2ページの日ごと
import io,contextlib,math
g={}
with contextlib.redirect_stdout(io.StringIO()): exec(open('cartwhy_1223.py',encoding='utf-8').read().split("open('cartwhy_1223.txt'")[0],g)
rng,PS,PG,z,T=[g[k] for k in('rng','PS','PG','z','T')]
out=[]
def P(*a):
    s=' '.join(str(i) for i in a); out.append(s); print(s)
BE=['ナノガラス脱毛パッド','high-end-nose-massager-white']
def split(A,B,lab,Aall=None):
    a={p:PS(p,A) for p in PG}; b={p:PS(p,B) for p in PG}
    ra=sum(v[1] for v in a.values())/sum(v[0] for v in a.values()); N=sum(v[0] for v in b.values()); C=sum(v[1] for v in b.values())
    # 新しいページ（A で 150 来訪未満）は全体の割合で見込む
    e={p:b[p][0]*(a[p][1]/a[p][0] if a[p][0]>=150 else ra) for p in b}
    be=sum(e[p] for p in BE); bc=sum(b[p][1] for p in BE)
    oe=sum(e[p] for p in b if p not in BE); oc=C-bc
    P(f"{lab}: 来訪 {N}・ふだんの割合 {ra:.2%} なら {N*ra:.0f} → 実際 {C}（{C-N*ra:+.0f}・{C/N:.2%}）")
    P(f"   ①来た人の行き先が変わった分（買われやすいページの広告を減らした・止めた／美容2本の割合が増えた） {be+oe-N*ra:+.1f}")
    P(f"   ②美容の2ページで入れなくなった分 {bc-be:+.1f}（見込み {be:.0f} → {bc}・z {(bc-be)/math.sqrt(be*(1-be/sum(b[p][0] for p in BE))):+.1f}）")
    P(f"   ③それ以外のページの中 {oc-oe:+.1f}（見込み {oe:.0f} → {oc}・z {(oc-oe)/math.sqrt(oe*(1-ra)):+.1f}）")
    P(f"   美容の2ページの来訪の割合 {sum(a[p][0] for p in BE)/sum(v[0] for v in a.values()):.0%} → {sum(b[p][0] for p in BE)/N:.0%}")
    return a,b
A=rng('2026-11-16','2026-12-11','W'); AE=rng('2026-11-21','2026-12-13','E')
P('■ 10. 足りないカートの内訳')
split(A,rng('2026-12-15','2026-12-22','W'),'平日 12/15〜22（6日）')
split(A,rng('2026-12-15','2026-12-18','W'),'平日 12/15〜18（4日）')
split(A,['2026-12-21','2026-12-22'],'平日 12/21〜22（2日）')
split(AE,['2026-12-19','2026-12-20'],'土日 12/19〜20')
P('\n■ 11. 行き先: 平日 11/16〜12/11 → 12/15〜22 で来訪の割合が変わったページ（ふだんのカートの割合つき）')
a={p:PS(p,A) for p in PG}; B=rng('2026-12-15','2026-12-22','W'); b={p:PS(p,B) for p in PG}
na=sum(v[0] for v in a.values()); nb=sum(v[0] for v in b.values())
for p in sorted(PG,key=lambda p:-abs(b[p][0]/nb-a[p][0]/na))[:12]:
    P('  ',p[:42],f"{a[p][0]/na:.1%} → {b[p][0]/nb:.1%}",f"ふだんのカート {a[p][1]/a[p][0]:.1%}" if a[p][0]>=60 else '新しい')
P('\n■ 12. 美容の2ページ 日ごと（来訪・カート・購入）')
for d in sorted(T):
    if d<'2026-12-01': continue
    P('  ',d[5:],'月火水木金土日'[g['D'].date.fromisoformat(d).weekday()],'｜'.join(f"{PG[p][d][0]}・{PG[p][d][1]}（{PG[p][d][1]/max(1,PG[p][d][0]):.1%}）・{PG[p][d][2]}" for p in BE))
o=[p for p in PG if p not in BE]
w=PS; s=lambda dd:[sum(PS(p,dd)[i] for p in o) for i in range(3)]
x,y=s(A),s(AE); P('\n■ 13. 美容以外のページ 土日祝と平日（11/16〜12/13）',f"{x[1]/x[0]:.2%} ↔ {y[1]/y[0]:.2%}（×{(y[1]/y[0])/(x[1]/x[0]):.2f}・z {z(y[1],y[0],x[1],x[0]):+.1f}）／購入 {x[2]/x[0]:.2%} ↔ {y[2]/y[0]:.2%}（z {z(y[2],y[0],x[2],x[0]):+.1f}）")
open('cartwhy3_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
