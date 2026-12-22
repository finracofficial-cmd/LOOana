# -*- coding: utf-8 -*-
# 12/22 22時台 ユーザー「激変したのは昨日今日なんだよな」: 12/21・12/22（どちらも 0〜21時台）だけを切り出して、商品ごとに前と比べる
import json,math,collections,re,os,sys
D=os.path.dirname(os.path.abspath(__file__))+'/'; R='/home/user/LOOana/'
S=json.load(open(D+'shop_raw.json',encoding='utf-8'))
src=open(R+'scripts/daily/ic1222/byprod/byprod_1222.py',encoding='utf-8').read(); g={}; i=src.index("N={"); exec(src[i:src.index('\n',i)],g); N=g['N']
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(int(k)+1)) if m>0 else 1
ge=lambda k,m: 1-le(k-1,m) if k>0 else 1
K=['sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout']
out=[]; p=out.append
def add(d,k,v):
    for i in range(len(v)): d[k][i]+=v[i]
# 店全体（0〜21時台）
T=collections.defaultdict(lambda:[0]*4); O=collections.defaultdict(lambda:[0,0.0]); 
for r in S['hr']:
    h=int(r['hour_of_day']) if 'T' not in str(r['hour_of_day']) else int(r['hour_of_day'][11:13])
    if h<=21: add(T,r['day'][:10],[int(r[k]) for k in K])
for r in S['od']:
    if int(r['hour_of_day'])<=21: add(O,r['day'][:10],[int(r['orders']),float(r['gross_sales'])+float(r['discounts'])])
p('■ ① 店全体・0〜21時台どうし（来訪｜カートに入れる割合｜来た100人の購入｜注文）')
W='月火水木金土日'; import datetime
for d in sorted(T):
    if d<'2026-12-08': continue
    t=T[d]; p(f"  {d[5:]}（{W[datetime.date.fromisoformat(d).weekday()]}） {t[0]:,}人｜{t[1]/t[0]*100:.2f}%｜{t[3]/t[0]*100:.2f}件｜注文 {O[d][0]}")
base=[d for d in T if '2026-11-25'<=d<='2026-12-20' and d!='2026-12-14']
b=[sum(T[d][i] for d in base) for i in range(4)]; two=[T['2026-12-21'][i]+T['2026-12-22'][i] for i in range(4)]
pair=sorted((sum(T[a][3] for a in (x,y))/sum(T[a][0] for a in (x,y))*100,x) for x,y in zip(sorted(base),sorted(base)[1:]))
p(f"  昨日＋今日 {two[0]:,}人・カート {two[1]/two[0]*100:.2f}%（ふだん {b[1]/b[0]*100:.2f}%）・購入 {two[3]} ↔ ふだんの割合なら {two[0]*b[3]/b[0]:.1f}（この数以下 {le(two[3],two[0]*b[3]/b[0]):.1%}）")
v=two[3]/two[0]*100; p(f"  2日ずつの窓 {len(pair)}個のうち、昨日＋今日（{v:.2f}件/100人）より低いもの {sum(a<v for a,_ in pair)}個（低い順 {'・'.join(f'{x[5:]}〜 {a:.2f}' for a,x in pair[:5])}）")
# 商品ごと
G=collections.defaultdict(lambda: collections.defaultdict(lambda:[0]*4))
for r in S['lp']:
    n=N.get((r['landing_page_path'] or '').replace('/products/',''),'ホットビューラー' if 'eyelash' in (r['landing_page_path'] or '') else 'そのほかのページ')
    d=r['day'][:10]; w='pre' if ('2026-12-15'<=d<='2026-12-20') else 'y' if d=='2026-12-21' else 't' if d=='2026-12-22' else 'e'
    add(G[n],w,[int(r[k]) for k in K])
# 11/25〜12/13（終日）の割合も合わせて「ふだん」にする
A=collections.defaultdict(lambda:[0]*4); o=json.load(open(R+'scripts/daily/ic1222/byprod/shop_pages_1125_1222_raw.json',encoding='utf-8'))
for r in o['a']+o['b']:
    if '2026-11-25'<=r['day'][:10]<='2026-12-13': add(A,N.get(r['landing_page_path'].replace('/products/',''),'そのほかのページ'),[int(r[k]) for k in K])
p('■ ② 商品のページごと（ふだん＝11/25〜12/20。割合の見込みは 11/25〜12/13 の終日＋12/15〜12/20 の 0〜21時台）')
p('  商品: 来た100人の購入 ふだん → 12/15〜20 → 昨日 → 今日｜昨日＋今日の来訪・カート 見込み→実際・購入 見込み→実際（この数以下 or 以上の確率）')
rows=[]
for n in G:
    a=[A[n][i]+G[n]['pre'][i] for i in range(4)]; y,t,q=G[n]['y'],G[n]['t'],G[n]['pre']; z=[y[i]+t[i] for i in range(4)]
    if z[0]<15: continue
    r100=lambda x:f"{x[3]/x[0]*100:.1f}" if x[0] else '-'
    if a[0]>=60: ec,e=z[0]*a[1]/a[0],z[0]*a[3]/a[0]
    else: ec=e=None
    rows.append((e-z[3] if e is not None else -99,n,a,q,y,t,z,ec,e))
for gap,n,a,q,y,t,z,ec,e in sorted(rows,reverse=True):
    r100=lambda x:f"{x[3]/x[0]*100:.1f}（{x[3]}/{x[0]}）" if x[0] else '-'
    s=f"  {n}: {a[3]/a[0]*100 if a[0] else 0:.1f} → {r100(q)} → {r100(y)} → {r100(t)}｜{z[0]}人"
    if e is not None: s+=f"・カート {ec:.1f}→{z[1]}（以下 {le(z[1],ec):.0%}・以上 {ge(z[1],ec):.0%}）・購入 {e:.1f}→{z[3]}（以下 {le(z[3],e):.0%}・以上 {ge(z[3],e):.0%}）・差 {-gap:+.1f}"
    p(s)
tot_e=sum(r[8] for r in rows if r[8] is not None); tot_z=sum(r[6][3] for r in rows if r[8] is not None)
p(f"  合計: 購入 見込み {tot_e:.1f} → 実際 {tot_z}（以下 {le(tot_z,tot_e):.1%}）")
car=['伸縮ガラスクリーナー','W固定スマホ車載ホルダー','ワイド水切りワイパー','クリアビューレインガードフィルム','高見えレザードアポケット']
for nm,L in (('美容の2商品',['ナノガラス脱毛パッド','スマートノーズEMS美顔器']),('車まわりの5商品（前からある）',car),('新しい3商品（油膜・ソーラー・スピン）',['油膜除去＆撥水ガラスクリーナー','ソーラー充電式トランクセンサーライト','電動スピンスクラバー'])):
    x=[r for r in rows if r[1] in L and r[8] is not None]; e=sum(r[8] for r in x); z=sum(r[6][3] for r in x); ec=sum(r[7] for r in x); zc=sum(r[6][1] for r in x)
    p(f"  {nm}: カート {ec:.1f}→{zc}（以下 {le(zc,ec):.1%}）・購入 {e:.1f}→{z}（以下 {le(z,e):.1%}）")
# Shopify の注文（商品全体）と Meta の広告費
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); g={}; exec(src[src.index('COST = {'):src.index('PRICE = {')],g); COST=g['COST']
nm=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','').strip()
def rd(f):
    t=json.load(open(D+f,encoding='utf-8'))['data']['data'].splitlines(); h=t[0][t[0].index('{')+1:t[0].index('}')].split(','); r=[]
    for l in t[1:]:
        v=l.strip().split(','); r.append({k:(x.strip('"') if x!='null' else '0') for k,x in zip(h,v)})
    return r
def cn(c):
    c=re.sub(r'\s*[vV]\d.*$','',c); return c
Q=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0,0.0])); M=collections.defaultdict(lambda: collections.defaultdict(lambda:[0.0]*7))
wd=lambda d:'pre' if d<='2026-12-20' else 'y' if d=='2026-12-21' else 't'
for r in S['pr']:
    if not r['product_title'] or 'VIP' in r['product_title'] or '優先配送' in r['product_title']: continue
    add(Q[nm(r['product_title'])],wd(r['day'][:10]),[int(r['orders']),int(r['net_items_sold']),float(r['gross_sales'])+float(r['discounts'])])
F=['cost','impressions','link_clicks','action_video_view','action_landing_page_view','offsite_conversions_fb_pixel_add_to_cart','offsite_conversions_fb_pixel_purchase']
for r in rd('meta_camp_day_raw.json'): add(M[cn(r['adcampaign_name'])],wd(r['date']),[float(r[k]) for k in F])
p('■ ③ 商品ごと: 注文/日・倍率・利益/日（12/15〜20 の6日平均 → 昨日 → 今日 22時すぎまで・原価は代表値の目安）｜1人呼ぶ値段｜見せる値段｜押す割合')
P=[]
for n in sorted(M,key=lambda n:-M[n]['pre'][0]-M[n]['y'][0]):
    if M[n]['y'][0]+M[n]['t'][0]<500: continue
    s=[]; pr=[]
    for w,dn in (('pre',6),('y',1),('t',1)):
        q,m=Q[n][w],M[n][w]; gp=q[2]-q[1]*COST.get(n,0); pr.append((gp-m[0])/dn)
        s.append((q[0]/dn, gp/m[0] if m[0] else 0,(gp-m[0])/dn, m[0]/m[2] if m[2] else 0, m[0]/m[1]*1000 if m[1] else 0, m[2]/m[1]*100 if m[1] else 0))
    P.append((pr[1]+pr[2]-2*pr[0],n)); f=lambda i,t:' → '.join(t.format(x[i]) for x in s)
    p(f"  {n}: 注文 {f(0,'{:.1f}')}｜倍率 {f(1,'{:.2f}')}｜利益 {f(2,'{:+,.0f}')}｜{f(3,'{:.0f}円')}｜{f(4,'{:,.0f}')}｜{f(5,'{:.2f}%')}")
p('  2日の利益が 12/15〜20 の平均より減った順: '+'・'.join(f"{n} {v:+,.0f}" for v,n in sorted(P)))
ma={w:[sum(M[n][w][i] for n in M) for i in range(7)] for w in ('pre','y','t')}
for w in ma: m=ma[w]; p(f"  広告全体 {w}: 広告費 {m[0]:,.0f}・クリック {m[2]:,.0f}・1人 {m[0]/m[2]:.0f}円・1,000回 {m[0]/m[1]*1000:,.0f}円・押す {m[2]/m[1]*100:.2f}%・着いた÷クリック {m[4]/m[2]:.2f}・カート÷クリック {m[5]/m[2]*100:.1f}%・購入÷クリック {m[6]/m[2]*100:.2f}%")
# 年代×性別
p('■ ④ Meta の年代（クリックあたりの購入・12/08〜20〔12/14 除く〕 → 昨日＋今日）')
Y=collections.defaultdict(lambda: collections.defaultdict(lambda:[0.0]*4))
for r in rd('meta_age_day_raw.json'):
    if r['date']=='2026-12-14' or r['age']=='Unknown' or r['gender'] not in('male','female'): continue
    w='B' if r['date']>='2026-12-21' else 'A'
    for k in ((r['age']),r['gender'],r['gender']+('18〜44' if r['age'] in('18-24','25-34','35-44') else '45以上'),'全部'): add(Y[k],w,[float(r[x]) for x in ('cost','link_clicks','offsite_conversions_fb_pixel_add_to_cart','offsite_conversions_fb_pixel_purchase')])
for k in ('全部','18-24','25-34','35-44','45-54','55-64','65+','female18〜44','female45以上','male18〜44','male45以上'):
    a,b=Y[k]['A'],Y[k]['B']; e=b[1]*a[3]/a[1]; p(f"  {k}: {a[3]/a[1]*100:.2f}% → {b[3]/b[1]*100:.2f}%（見込み {e:.1f} → {b[3]:.0f}・以下 {le(b[3],e):.0%}）・カート {b[1]*a[2]/a[1]:.0f}→{b[2]:.0f}・取り分 {a[0]/Y['全部']['A'][0]*100:.0f}→{b[0]/Y['全部']['B'][0]*100:.0f}%")
# 入口・端末
p('■ ⑤ 入口・端末（0〜21時台・来た100人の購入 12/10〜20〔12/14 除く〕 → 昨日＋今日）')
E=collections.defaultdict(lambda: collections.defaultdict(lambda:[0]*3))
for r in S['os']:
    d=r['day'][:10]
    if d=='2026-12-14': continue
    for k in (f"{r['session_device_os'] or 'なし'}×{r['referrer_name'] or 'なし'}",): add(E[k],'B' if d>='2026-12-21' else 'A',[int(r['sessions']),int(r['sessions_with_cart_additions']),int(r['sessions_that_completed_checkout'])])
for k in sorted(E,key=lambda k:-E[k]['B'][0])[:9]:
    a,b=E[k]['A'],E[k]['B']; e=b[0]*a[2]/a[0]; p(f"  {k}: {a[2]/a[0]*100:.2f} → {b[2]/b[0]*100:.2f}件（{b[0]}人・カート {b[0]*a[1]/a[0]:.1f}→{b[1]}・購入 {e:.1f}→{b[2]}・以下 {le(b[2],e):.0%}）")
# 今日の時間帯
p('■ ⑥ 昨日・今日の時間帯（来訪・カート・購入 見込み→実際。見込みは 11/25〜12/20 の同じ時間帯の割合）')
H=collections.defaultdict(lambda: collections.defaultdict(lambda:[0]*4))
bl=lambda h:'0〜5' if h<=5 else '6〜10' if h<=10 else '11〜14' if h<=14 else '15〜18' if h<=18 else '19〜21' if h<=21 else None
for r in S['hr']:
    h=int(r['hour_of_day']); b_=bl(h); d=r['day'][:10]
    if not b_ or d=='2026-12-14': continue
    add(H[b_],{'2026-12-21':'y','2026-12-22':'t'}.get(d,'A'),[int(r[k]) for k in K])
for b_ in ('0〜5','6〜10','11〜14','15〜18','19〜21'):
    a=H[b_]['A']; s=[]
    for w,l in (('y','昨日'),('t','今日')):
        x=H[b_][w]; s.append(f"{l} {x[0]}人・カート {x[0]*a[1]/a[0]:.1f}→{x[1]}・購入 {x[0]*a[3]/a[0]:.1f}→{x[3]}")
    p(f"  {b_}時台: "+'｜'.join(s))
open(D+'two2_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
