# -*- coding: utf-8 -*-
import json,collections,math,datetime
S=json.load(open('shop_breaks_raw.json'))['data']; out=[]; P=lambda s='': out.append(s)
K=('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')
lpv=lambda k:{r['landing_page_path']:[int(r[c]) for c in K] for r in S[k]['tableData']['rows']}
A,B,Z0=lpv('lp1'),lpv('lp2'),lpv('lp0')
NM={'nano-fine-fiber':'伸縮ガラスクリーナー','washable-reusable':'ナノガラス脱毛パッド','vacuum-adsorption':'W固定スマホ車載ホルダー','soft-silicone-car':'ワイド水切りワイパー'}
P('■ 着いたページごと: 土日 12/19-20 ↔ 月火 12/21-22（100人あたり購入・カート%）｜ふだん 12/01-18')
ta=[sum(v[i] for v in A.values()) for i in range(4)]; tb=[sum(v[i] for v in B.values()) for i in range(4)]
keys=sorted(set(A)|set(B),key=lambda k:-(A.get(k,[0])[0]+B.get(k,[0])[0]))
exp=0; mix=0
for k in keys[:18]:
    a=A.get(k,[0]*4); b=B.get(k,[0]*4); z=Z0.get(k,[0]*4); f=lambda x,i: f"{100*x[i]/x[0]:.1f}" if x[0] else '-'
    P(f"  {k[-46:]}｜土日 {a[0]}人 カート{f(a,1)} 購入{a[3]}（{f(a,3)}）｜月火 {b[0]}人 カート{f(b,1)} 購入{b[3]}（{f(b,3)}）｜ふだん {z[0]}人 カート{f(z,1)} 購入{f(z,3)}")
# 顔ぶれの分: 月火の人の行き先に、ふだんのページごとの割合を当てる
def mixrate(X,i):
    n=sum(v[0] for v in X.values()); s=0; m=0
    for k,v in X.items():
        z=Z0.get(k)
        if z and z[0]>=100: s+=v[0]*z[i]/z[0]; m+=v[0]
    return s/m,m/n
for i,n in ((1,'カート'),(3,'購入')):
    ra,ca=mixrate(A,i); rb,cb=mixrate(B,i); P(f"  行き先の顔ぶれだけで見込む{n}%: 土日 {100*ra:.2f} ↔ 月火 {100*rb:.2f}（×{rb/ra:.2f}・対象 {ca:.0%}/{cb:.0%}）｜実際 {100*ta[i]/ta[0]:.2f} ↔ {100*tb[i]/tb[0]:.2f}（×{(tb[i]/tb[0])/(ta[i]/ta[0]):.2f}）")
# 端末×入口
G=collections.defaultdict(lambda:[0]*4); G0=collections.defaultdict(lambda:[0]*4)
seg=lambda r:(str(r['session_device_os']),str(r['referrer_name']))
for r in S['os']['tableData']['rows']:
    d=r['day']; g={'2026-12-19':'土日','2026-12-20':'土日','2026-12-21':'月火','2026-12-22':'月火'}.get(d)
    v=[int(r[c]) for c in K]
    t=G[(g,)+seg(r)] if g else (G0[seg(r)] if d!='2026-12-14' else [0]*4)
    for i in range(4): t[i]+=v[i]
P(); P('■ 端末×入口')
for s in sorted(G0,key=lambda s:-G0[s][0])[:9]:
    a=G[('土日',)+s]; b=G[('月火',)+s]; z=G0[s]; P(f"  {s[0]}・{s[1]}｜土日 {a[0]}人 {a[3]}件（{100*a[3]/max(a[0],1):.1f}）｜月火 {b[0]}人 {b[3]}件（{100*b[3]/max(b[0],1):.1f}）｜ふだん {100*z[3]/z[0]:.1f}")
# 国
C=collections.defaultdict(lambda:[0,0,0])
for r in S['co']['tableData']['rows']:
    c=C[(r['day'],'日本' if r['session_country']=='Japan' else '海外')]
    for i,x in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): c[i]+=int(r[x])
P(); P('■ 日本からの来訪だけ（海外＝巡回とみられる）'); 
for d in sorted({k[0] for k in C}): j=C[(d,'日本')]; o=C[(d,'海外')]; P(f"  {d}: 日本 {j[0]}・100人 {100*j[2]/j[0]:.2f}｜海外 {o[0]}")
# リピート
R=collections.defaultdict(lambda:[0,0])
for r in S['nr']['tableData']['rows']: R[r['day']][0 if r['new_or_returning_customer']=='New' else 1]+=int(r['orders'])
wd=lambda d: datetime.date.fromisoformat(d).weekday(); 
for n,ds in (('土日 11/28-12/13',[d for d in R if wd(d)>=5 and d<'2026-12-19']),('平日 11/24-12/18',[d for d in R if wd(d)<5 and d<'2026-12-19' and d>'2026-11-23']),('12/19-20',['2026-12-19','2026-12-20']),('12/21-22',['2026-12-21','2026-12-22'])):
    a=sum(R[d][0] for d in ds); b=sum(R[d][1] for d in ds); P(f"  2回目以降の客 {n}: {b}/{a+b}（{b/(a+b):.0%}・1日 {b/len(ds):.1f}件）")
# 入口の印
M=collections.defaultdict(lambda:[0]*4)
for r in S['md']['tableData']['rows']:
    d=r['day']; 
    if d in ('2026-12-14','2026-10-12','2026-11-03','2026-11-23') : continue
    g='土日直' if d in ('2026-12-19','2026-12-20') else '月火直' if d>='2026-12-21' else ('土日' if wd(d)>=5 else '平日')
    m='広告' if r['utm_medium']=='paid' else '印なし' if not r['utm_medium'] else 'ほか'
    for i,c in enumerate(K): M[(g,m)][i]+=int(r[c])
P(); P('■ 広告から来た人／印の無い人')
for m in ('広告','印なし'):
    P('  '+m+': '+'｜'.join(f"{g} {M[(g,m)][0]:,}人 カート{100*M[(g,m)][1]/M[(g,m)][0]:.2f} 購入{100*M[(g,m)][3]/M[(g,m)][0]:.2f}" for g in ('土日','平日','土日直','月火直')))
# Meta 年代
D=collections.defaultdict(lambda:[0]*5)
for l in json.load(open('meta_agegender_1123_1222_raw.json'))['data']['data'].splitlines()[1:]:
    q=l.strip().split(','); d,a,g=q[:3]; v=[0 if x=='null' else float(x) for x in q[3:]]
    if d in ('2026-11-23','2026-12-14') or a=='Unknown': continue
    k='土日直' if d in ('2026-12-19','2026-12-20') else '月直' if d=='2026-12-21' else None if d=='2026-12-22' else ('土日' if wd(d)>=5 else '平日')
    if not k: continue
    ag='18〜44' if a in ('18-24','25-34','35-44') else '45〜64' if a in ('45-54','55-64') else '65+'
    for kk in ((k,ag),(k,'全部')):
        for i,j in enumerate((0,1,2,4,5)): D[kk][i]+=v[j]
P(); P('■ Meta の年代ごと（11/24〜12/18 の土日 ↔ 平日・購入÷クリック・カート÷クリック・1人呼ぶ値段・見せる値段）')
for ag in ('18〜44','45〜64','65+','全部'):
    s=[]
    for k in ('土日','平日','土日直','月直'):
        c=D[(k,ag)]; s.append(f"{k} {100*c[4]/c[2]:.2f}%・{100*c[3]/c[2]:.1f}%・{c[0]/c[2]:.0f}円・{1000*c[0]/c[1]:,.0f}円")
    a,b=D[('土日',ag)],D[('平日',ag)]; p=(a[4]+b[4])/(a[2]+b[2]); zz=(a[4]/a[2]-b[4]/b[2])/math.sqrt(p*(1-p)*(1/a[2]+1/b[2])); P(f"  {ag}: "+'｜'.join(s)+f"｜土日÷平日 ×{(a[4]/a[2])/(b[4]/b[2]):.2f}（z {zz:+.1f}）")
open('breaks_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
