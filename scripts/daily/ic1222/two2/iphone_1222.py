# -*- coding: utf-8 -*-
# 昨日・今日の落ち込みは iPhone だけか: OS ごと・2日ずつの窓で並べる（0〜21時台どうし）
import json,math,collections,os,datetime
D=os.path.dirname(os.path.abspath(__file__))+'/'; S=json.load(open(D+'shop_os_raw.json',encoding='utf-8'))
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(int(k)+1)) if m>0 else 1
out=[]; p=out.append
K=['sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout']
W='月火水木金土日'
def daily(rows,ref=None):
    T=collections.defaultdict(lambda:[0]*4)
    for r in rows:
        if ref and (r['referrer_name'] or 'なし')!=ref: continue
        for i,k in enumerate(K): T[r['day'][:10]][i]+=int(r[k])
    return T
B={'iPhone':daily(S['io']),'Android':daily(S['an']),'iPhone の Instagram':daily(S['io'],'instagram'),'iPhone の Facebook':daily(S['io'],'facebook'),'iPhone の入口なし':daily(S['io'],'なし')}
p('■ ① OS ごと（来た100人の購入・カートに入れる割合）。ふだん＝11/20〜12/20（12/14 除く）')
for n,T in B.items():
    base=[d for d in sorted(T) if d<='2026-12-20' and d!='2026-12-14']; b=[sum(T[d][i] for d in base) for i in range(4)]
    z=[T['2026-12-21'][i]+T['2026-12-22'][i] for i in range(4)]
    e=z[0]*b[3]/b[0]; ec=z[0]*b[1]/b[0]; r=z[3]/z[0]*100; c=z[1]/z[0]*100
    ww=[(sum(T[x][3] for x in q)/sum(T[x][0] for x in q)*100,sum(T[x][1] for x in q)/sum(T[x][0] for x in q)*100,q[0]) for q in zip(base,base[1:])]
    p(f"  {n}: 購入 {b[3]/b[0]*100:.2f} → 昨日 {T['2026-12-21'][3]/T['2026-12-21'][0]*100:.2f}・今日 {T['2026-12-22'][3]/T['2026-12-22'][0]*100:.2f}件（{z[0]:,}人・見込み {e:.1f}→{z[3]}・以下 {le(z[3],e):.1%}）｜カート {b[1]/b[0]*100:.2f}→{c:.2f}%（{ec:.1f}→{z[1]}・以下 {le(z[1],ec):.1%}）｜2日の窓 {len(ww)}個で購入がこれより低い {sum(a<r for a,_,_ in ww)}・カートがこれより低い {sum(x<c for _,x,_ in ww)}（低い順 {'・'.join(f'{q[5:]}〜{a:.2f}' for a,_,q in sorted(ww)[:4])}）")
p('■ ② 日ごと（iPhone｜Android の来た100人の購入・カート）')
for d in sorted(B['iPhone']):
    if d<'2026-12-08': continue
    i,a=B['iPhone'][d],B['Android'][d]; p(f"  {d[5:]}（{W[datetime.date.fromisoformat(d).weekday()]}）: {i[3]/i[0]*100:.2f}件・{i[1]/i[0]*100:.1f}%（{i[0]}人）｜{a[3]/a[0]*100:.2f}件・{a[1]/a[0]*100:.1f}%（{a[0]}人）")
# Meta 側
t=json.load(open(D+'meta_device_day_raw.json',encoding='utf-8'))['data']['data'].splitlines(); h=t[0][t[0].index('{')+1:t[0].index('}')].split(',')
M=collections.defaultdict(lambda: collections.defaultdict(lambda:[0.0]*6))
for l in t[1:]:
    r=dict(zip(h,l.strip().split(','))); k='iPhone' if r['impression_device']=='iphone' else 'Android' if r['impression_device']=='android_smartphone' else None
    if k: 
        for i,x in enumerate(h[2:]): M[k][r['date']][i]+=0 if r[x]=='null' else float(r[x])
p('■ ③ Meta の数えた数（終日・今日は 22時すぎまで）: クリック100回の購入・カート・1人呼ぶ値段')
for k in M:
    base=[d for d in sorted(M[k]) if d<='2026-12-20' and d!='2026-12-14']; b=[sum(M[k][d][i] for d in base) for i in range(6)]; z=[M[k]['2026-12-21'][i]+M[k]['2026-12-22'][i] for i in range(6)]
    ww=[(sum(M[k][x][5] for x in q)/sum(M[k][x][2] for x in q)*100,q[0]) for q in zip(base,base[1:])]; r=z[5]/z[2]*100; e=z[2]*b[5]/b[2]
    p(f"  {k}: 購入 {b[5]/b[2]*100:.2f}→{r:.2f}%（見込み {e:.1f}→{z[5]:.0f}・以下 {le(z[5],e):.1%}・これより低い2日 {sum(a<r for a,_ in ww)}/{len(ww)}）・カート {b[4]/b[2]*100:.1f}→{z[4]/z[2]*100:.1f}%・1人 {b[0]/b[2]:.0f}→{z[0]/z[2]:.0f}円・着いた÷クリック {b[3]/b[2]:.2f}→昨日 {M[k]['2026-12-21'][3]/M[k]['2026-12-21'][2]:.2f}・今日 {M[k]['2026-12-22'][3]/M[k]['2026-12-22'][2]:.2f}")
# iPhone の商品ページ
src=open('/home/user/LOOana/scripts/daily/ic1222/byprod/byprod_1222.py',encoding='utf-8').read(); g={}; i=src.index("N={"); exec(src[i:src.index('\n',i)],g); N=g['N']
P=collections.defaultdict(lambda:[[0]*3,[0]*3])
for r in S['pg']:
    d=r['day'][:10]
    if d=='2026-12-14': continue
    n=N.get((r['landing_page_path'] or '').replace('/products/',''),'そのほか'); x=P[n][d>='2026-12-21']
    for j,k in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): x[j]+=int(r[k])
p('■ ④ iPhone の商品ページごと（12/10〜20 の終日 → 昨日＋今日）')
for n,(a,b) in sorted(P.items(),key=lambda x:-x[1][1][0]):
    if b[0]<30 or a[0]<60: continue
    e=b[0]*a[2]/a[0]; p(f"  {n}: {a[2]/a[0]*100:.1f}→{b[2]/b[0]*100:.1f}件（{b[0]}人・カート {b[0]*a[1]/a[0]:.1f}→{b[1]}・購入 {e:.1f}→{b[2]}・以下 {le(b[2],e):.0%}）")
open(D+'iphone_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
