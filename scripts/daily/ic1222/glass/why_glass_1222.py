# -*- coding: utf-8 -*-
import json, csv, collections, math, random, datetime as dt, re
R='/home/user/LOOana/'; out=[]
def P(s=''): out.append(s); print(s)
def rows(f):
    t=json.load(open(f)); s=t['data']['data'] if isinstance(t['data'],dict) else t['data']
    L=s.splitlines(); h=re.search(r'\{(.*)\}',L[0]).group(1).split(','); n=len(h)
    r=[]
    for l in L[1:]:
        p=l.strip().split(',')
        if len(p)>n: p=[','.join(p[:len(p)-n+1])]+p[len(p)-n+1:]
        r.append(dict(zip(h,p)))
    return r
F=lambda x: 0. if x in('null','',None) else float(x)
K=('cost','impressions','link_clicks','offsite_conversions_fb_pixel_add_to_cart','offsite_conversions_fb_pixel_purchase')
def seg(rs,cond):
    g=collections.defaultdict(lambda:[0.]*5)
    for r in rs:
        if r['age']=='Unknown' or r['gender']=='unknown' or not cond(r): continue
        for i,k in enumerate(K): g[(r['age'],r['gender'])][i]+=F(r[k])
    return g
G='伸縮ガラスクリーナー'
nov=rows('meta_age_all_1102_1122_raw.json'); gl=rows('meta_glass_age_1123_1221_raw.json'); ot=rows('meta_others_age_1208_1221_raw.json')
gN=seg(nov,lambda r:r['adcampaign_name']==G); oN=seg(nov,lambda r:r['adcampaign_name']!=G)
gD=seg(gl,lambda r:r['date']>='2026-12-08'); oD=seg(ot,lambda r:True)
def split(a,b,w,num,den):   # 顔ぶれの分・同じ相手の中
    A=sum(v[num] for v in a.values())/sum(v[den] for v in a.values()); B=sum(v[num] for v in b.values())/sum(v[den] for v in b.values())
    ib=sum(v[1] for v in b.values()); exp=sum(b[k][1]/ib*(a[k][num]/a[k][den]) for k in b if k in a and a[k][den])
    return A,B,exp/A,B/exp
P('■ ①呼ぶ値段の上がりは相場か、この商品だけか（11/2〜11/22 → 12/8〜12/21・年代×性別でそろえる）')
for nm,a,b in ((G,gN,gD),('ほかの広告',oN,oD)):
    c=split(a,b,None,0,1); t=split(a,b,None,2,1)
    P(f"  {nm}: 1,000回見せる値段 {c[0]*1000:,.0f} → {c[1]*1000:,.0f}円（×{c[1]/c[0]:.2f}）＝ 届いた相手が変わった分 ×{c[2]:.2f} × 同じ相手の中 ×{c[3]:.2f}｜押す割合 {t[0]:.2%} → {t[1]:.2%}（×{t[1]/t[0]:.2f}）＝ 相手 ×{t[2]:.2f} × 同じ相手の中 ×{t[3]:.2f}")
P('  届いた相手（表示の割合）: 45歳以上 '+f"{sum(v[1] for k,v in gN.items() if k[0] in('45-54','55-64','65+'))/sum(v[1] for v in gN.values()):.0%} → {sum(v[1] for k,v in gD.items() if k[0] in('45-54','55-64','65+'))/sum(v[1] for v in gD.values()):.0%}")
P('■ ②新しく届いた人（1,000回見せたうち）')
rc={k:{r['adset_name']:(F(r['reach']),F(r['impressions'])) for r in rows(f'reach_0907_{k}_raw.json')} for k in('1004','1122','1207','1221')}
for a in (G,G+' sabu'):
    pr=(0.,0.); s=[]
    for k,l in (('1004','9/7〜10/4'),('1122','〜11/22'),('1207','11/23〜12/7'),('1221','12/8〜12/21')):
        if a in rc[k]:
            x=rc[k][a]; s.append(f"{l} {(x[0]-pr[0])/(x[1]-pr[1])*1000:.0f}人"); pr=x
    P(f"  {a}: "+' → '.join(s)+f"｜累計 {pr[0]:,.0f}人・1人 {pr[1]/pr[0]:.2f}回")
P('■ ③悪い日は、運だけでどれくらい出るか')
sh=json.load(open('shop_glass_raw.json'))['data']; lp=[(r['day'],int(r['sessions']),int(r['sessions_with_cart_additions']),int(r['sessions_that_reached_checkout']),int(r['sessions_that_completed_checkout'])) for r in sh['lp']['tableData']['rows'] if r['day']<'2026-12-22']
for a,b in (('2026-10-26','2026-12-07'),('2026-12-08','2026-12-21')):
    L=[r for r in lp if a<=r[0]<=b]; n=sum(r[1] for r in L)
    for nm,i in (('カート',2),('購入',4)):
        p=sum(r[i] for r in L)/n; chi=sum((r[i]-r[1]*p)**2/(r[1]*p*(1-p)) for r in L); 
        P(f"  {a[5:]}〜{b[5:]}（{len(L)}日） {nm}の割合 {p:.2%}・日ごとのばらつき ÷ 運だけのばらつき = {math.sqrt(chi/(len(L)-1)):.2f}倍")
random.seed(1222)
def pois(m):
    L=math.exp(-m); k=0; q=1.
    while True:
        q*=random.random()
        if q<=L: return k
        k+=1
# 12/8〜21 の実際の広告費・1日ごと。注文は 広告費×(倍率の平均) に見合う数、1注文の個数の並びは 1個78%・2個16%・3個6%（平均1.28）
S=collections.defaultdict(float)
for r in csv.DictReader(open(R+'data/daily/daily_sales.csv',encoding='utf-8')):
    if r['name']==G: S[r['date']]+=float(r['gross'])-float(r['disc'])
sp=collections.defaultdict(float); ck=collections.defaultdict(float)
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv',encoding='utf-8')):
    if r['campaign']==G: sp[r['date']]+=float(r['cost'] or 0); ck[r['date']]+=float(r['link_clicks'] or 0)
gpu={1:3980-988,2:7164-2*988,3:10149-3*988}
def sim(days,ratio,N=20000):
    mean=.78*gpu[1]+.16*gpu[2]+.06*gpu[3]; c1=c2=0; hist=collections.Counter(); deep=collections.Counter()
    for _ in range(N):
        lo=0; dp=0
        for d in days:
            k=pois(sp[d]*ratio/mean); g=0
            for _ in range(k): u=random.random(); g+=gpu[1] if u<.78 else gpu[2] if u<.94 else gpu[3]
            lo+=g/sp[d]<1.0; dp+=g/sp[d]<=0.75
        hist[lo]+=1; deep[dp]+=1
    m=sum(k*v for k,v in hist.items())/N; md=sum(k*v for k,v in deep.items())/N
    return m, md, sum(v for k,v in deep.items() if k>=4)/N
D=lambda s:dt.date.fromisoformat(s); rng=lambda a,b:[(D(a)+dt.timedelta(i)).isoformat() for i in range((D(b)-D(a)).days+1)]
W=rng('2026-12-08','2026-12-21')
m=sim(W,1.33); P(f"  いまの広告費（1日 約2万円）・本当の倍率が 1.33 のまま変わらない商品でも、14日のうち赤字の日は平均 {m[0]:.1f}日・倍率 0.75 以下の日は {m[1]:.1f}日（実際は 0.75 以下が4日＝12/8・9・18・21。4日以上出る確率 {m[2]:.0%}）")
m=sim(W,2.53); P(f"  9月の倍率 2.53 なら: 赤字の日 {m[0]:.1f}日・0.75 以下 {m[1]:.1f}日")
P('■ ④「買われない日」は前からあったか（来た1人から残る粗利が、その期間の平均の6割以下だった日）')
un={}
for a,b in (('2026-09-14','2026-10-04'),('2026-10-05','2026-11-01'),('2026-11-02','2026-11-29'),('2026-11-30','2026-12-21')):
    ds=rng(a,b); gp={d:S[d]*(1-988/3980*1.02) for d in ds}; tot=sum(gp.values())/sum(ck[d] for d in ds); cpv=sum(sp[d] for d in ds)/sum(ck[d] for d in ds)
    low=[d for d in ds if gp[d]/ck[d]<=.6*tot]; red=[d for d in ds if gp[d]<sp[d]]
    P(f"  {a[5:]}〜{b[5:]}: {len(ds)}日のうち 買われない日 {len(low)}日（{len(low)/len(ds):.0%}）・赤字の日 {len(red)}日｜1人呼ぶ値段 {cpv:.0f}円・来た1人から残る粗利 {tot:.0f}円")
bad=['2026-12-08','2026-12-09','2026-12-17','2026-12-18','2026-12-21']; g=sum(S[d]*(1-988/3980*1.02) for d in bad); c=sum(ck[d] for d in bad)
P(f"  悪かった5日（{'・'.join(d[5:] for d in bad)}）の来た1人から残る粗利 {g/c:.0f}円。9月の1人呼ぶ値段 53円なら倍率 {g/c/53:.2f}（黒字）・11月の 70円なら {g/c/70:.2f}・いまの {sum(sp[d] for d in bad)/c:.0f}円だと {g/sum(sp[d] for d in bad):.2f}")
P('■ ⑤ほかの商品に流れていないか（このキャンペーンの印つきの注文が、どの商品を買ったか）')
cr=sh['cross']['tableData']['rows']; short=lambda t:re.sub(r'【[^】]*】','',t).replace('LOOTY','').strip()
for a,b in (('2026-11-23','2026-12-07'),('2026-12-08','2026-12-17'),('2026-12-18','2026-12-21')):
    q=collections.Counter()
    for r in cr:
        if a<=r['day']<=b and r['product_title'] and 'VIP' not in r['product_title']: q[short(r['product_title'])]+=int(r['orders'])
    t=sum(q.values()); P(f"  {a[5:]}〜{b[5:]}: 計 {t}件｜"+'・'.join(f"{k} {v}" for k,v in q.most_common(5)))
yu=json.load(open('shop_glass2_raw.json'))['data']['yu']['tableData']['rows']; P('  油膜除去＆撥水ガラスクリーナーの注文: '+'・'.join(f"{r['day'][5:]} {r['order_utm_campaign'] or '印なし'} {r['orders']}件" for r in yu))
P('■ ⑥1注文の個数')
rf=sh['ref']['tableData']['rows']
for a,b in (('2026-11-23','2026-12-07'),('2026-12-08','2026-12-21')):
    o=sum(int(r['orders']) for r in rf if a<=r['day']<=b); i=sum(int(r['net_items_sold'] or 0) for r in rf if a<=r['day']<=b); t=sum(int(r['orders']) for r in rf if a<=r['day']<=b and r['order_utm_campaign']=='52565416390612')
    P(f"  {a[5:]}〜{b[5:]}: {o}注文・{i}個・1注文 {i/o:.2f}個｜この広告の印つき {t}件（{t/o:.0%}）")
P('■ ⑦悪かった5日 ↔ ほかの9日（Meta・12/8〜21）: 届いた相手・配信面は違ったか')
b=seg(gl,lambda r:r['date'] in bad); g2=seg(gl,lambda r:'2026-12-08'<=r['date']<='2026-12-21' and r['date'] not in bad)
cb=sum(v[2] for v in b.values()); e=sum(b[k][2]*g2[k][3]/g2[k][2] for k in b if g2[k][2]); e2=sum(b[k][2]*g2[k][4]/g2[k][2] for k in b if g2[k][2])
P(f"  年代×性別: カート÷クリック ほかの9日 {sum(v[3] for v in g2.values())/sum(v[2] for v in g2.values()):.1%} → 悪い5日 {sum(v[3] for v in b.values())/cb:.1%}。相手をそろえた見込み {e:.0f}件 ↔ 実際 {sum(v[3] for v in b.values()):.0f}件｜購入 見込み {e2:.0f} ↔ 実際 {sum(v[4] for v in b.values()):.0f}")
pl=rows('meta_glass_place_1123_1221_raw.json'); pp=lambda r:{'instagram_reels':'IGリール','instagram_stories':'IGストーリーズ','threads_feed':'Threads','facebook_reels':'FBリール'}.get(r['platform_position'],('IGフィード' if r['publisher_platform']=='instagram' else 'FBフィード') if r['platform_position']=='feed' else 'そのほか')
for nm,cond in (('11/23〜12/7',lambda r:r['date']<'2026-12-08'),('ほかの9日',lambda r:r['date']>='2026-12-08' and r['date'] not in bad),('悪い5日',lambda r:r['date'] in bad)):
    q=collections.defaultdict(lambda:[0.]*5)
    for r in pl:
        if cond(r):
            for i,k in enumerate(K): q[pp(r)][i]+=F(r[k])
    t=sum(v[2] for v in q.values()); P(f"  {nm}: "+'・'.join(f"{k} クリック{v[2]/t:.0%}/カート{v[3]/v[2]:.0%}" for k,v in sorted(q.items(),key=lambda x:-x[1][2]) if v[2]))
open('why_glass_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
