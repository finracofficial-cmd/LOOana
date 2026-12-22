# -*- coding: utf-8 -*-
# iOS の版 × ブラウザ × 日（0〜21時台・11/20〜12/22）
import json,math,collections,os,datetime
T='/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/mcp-Shopify-graphql_query-cdomqjbsiibr.txt'
D=os.path.dirname(os.path.abspath(__file__))+'/'
if not os.path.exists(D+'shop_ios_ver_raw.json'):
    o=json.load(open(T,encoding='utf-8')); json.dump({k:(v['tableData'] or {}).get('rows',[]) for k,v in o['data'].items()},open(D+'shop_ios_ver_raw.json','w',encoding='utf-8'),ensure_ascii=False)
S=json.load(open(D+'shop_ios_ver_raw.json',encoding='utf-8'))
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(int(k)+1)) if m>0 else 1
out=[]; p=out.append; W='月火水木金土日'
print({k:len(v) for k,v in S.items()}, S['y'][:2])
K=('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')
G=collections.defaultdict(lambda: collections.defaultdict(lambda:[0]*4)); B=collections.defaultdict(lambda:[0.0,0])
for r in S['x']:
    d=r['day'][:10]; v=r['session_device_os_version'] or '?'; b=r['session_device_browser'] or '?'; n=int(r['sessions'])
    for k in ((('27' if v.startswith('27') else '27より前'),'全部'),(('27' if v.startswith('27') else '27より前'),b),('全部',b),('全部','全部')):
        for i,x in enumerate(K): G[k][d][i]+=int(r[x])
        B[(k,d)][0]+=float(r['bounce_rate'])*n; B[(k,d)][1]+=n
def show(k):
    T=G[k]
    if sum(T[d][0] for d in T)<200: p(f'  iOS {k[0]}・{k[1]}: 人数が少ない'); return
    base=[d for d in sorted(T) if d<='2026-12-20' and d!='2026-12-14' and T[d][0]>=15]; b=[sum(T[d][i] for d in base) for i in range(4)]; z=[T['2026-12-21'][i]+T['2026-12-22'][i] for i in range(4)]
    ww=[(sum(T[x][3] for x in q)/sum(T[x][0] for x in q)*100,q[0]) for q in zip(base,base[1:])]; r=z[3]/z[0]*100; e=z[0]*b[3]/b[0]; ec=z[0]*b[1]/b[0]
    bo=lambda ds: sum(B[(k,d)][0] for d in ds)/sum(B[(k,d)][1] for d in ds)*100
    p(f"  iOS {k[0]}・{k[1]}: 購入 {b[3]/b[0]*100:.2f}→{r:.2f}件（{z[0]}人・{e:.1f}→{z[3]}・以下 {le(z[3],e):.2%}）・カート {ec:.1f}→{z[1]}（以下 {le(z[1],ec):.2%}）・カートのあと {b[3]/b[1]*100:.0f}→{z[3]/max(1,z[1])*100:.0f}%・すぐ帰る {bo(base):.1f}→{bo(['2026-12-21','2026-12-22']):.1f}%・これより低い2日 {sum(a<r for a,_ in ww)}/{len(ww)}（低い順 {'・'.join(f'{q[5:]}〜{a:.2f}' for a,q in sorted(ww)[:3])}）")
p('■ iOS の版とブラウザ（ふだん＝11/20〜12/20 → 昨日＋今日）')
for k in (('27','全部'),('27より前','全部'),('27','Instagram'),('27より前','Instagram'),('27','Facebook'),('27','Mobile Safari'),('27','Mobile Safari UI/WKWebView')): show(k)
p('■ 日ごと（iOS 27 の取り分｜iOS 27 の購入・カート｜27より前の購入）')
for d in sorted(G[('全部','全部')]):
    if d<'2026-12-08': continue
    a,b,t=G[('27','全部')][d],G[('27より前','全部')][d],G[('全部','全部')][d]
    p(f"  {d[5:]}（{W[datetime.date.fromisoformat(d).weekday()]}）: {a[0]/t[0]*100:.0f}%｜{a[3]/a[0]*100:.2f}件・{a[1]/a[0]*100:.1f}%｜{b[3]/b[0]*100:.2f}件・{b[1]/b[0]*100:.1f}%（{b[0]}人）")
V=collections.defaultdict(lambda: collections.defaultdict(lambda:[0]*3))
for r in S['y']:
    if r['session_device_browser']!='Instagram': continue
    for i,x in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): V[r['session_device_browser_version'] or '?'][r['day'][:10]][i]+=int(r[x])
p('■ Instagram アプリの版（12/12〜・人数の多い順）: 12/12〜20 → 昨日＋今日')
for v in sorted(V,key=lambda v:-sum(x[0] for x in V[v].values()))[:12]:
    a=[sum(V[v][d][i] for d in V[v] if d<'2026-12-21' and d!='2026-12-14') for i in range(3)]; b=[sum(V[v][d][i] for d in V[v] if d>='2026-12-21') for i in range(3)]
    p(f"  {v}: {a[0]}人 {a[2]/a[0]*100 if a[0] else 0:.2f}件・カート {a[1]/a[0]*100 if a[0] else 0:.1f}% → {b[0]}人 {b[2]/b[0]*100 if b[0] else 0:.2f}件・カート {b[1]/b[0]*100 if b[0] else 0:.1f}%｜初めて見た日 {min(V[v])[5:]}")
open(D+'ios27_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
