# -*- coding: utf-8 -*-
"""12/22 14時台: 予算を増やすと儲かるのか（減らすと儲かるのか）を、過去の予算の変更で確かめる。保存済みのファイルだけ。
商品ごと（同じ商品のキャンペーンは足す）に、日予算の合計を ±10% 以上変えた日 d を集める（7/19〜12/19・出して15日目以降・カタログは入れない）。
後: d 〜 次に変える日の前日まで（最大7日・最低2日）。
前: 「決めるときに見た直近の良し悪し」が混ざらないように d−21〜d−8（B）。くらべのため d−3〜d−1（A）と d−14〜d−4（C）も出す。
同じ日のほかの商品（その日に予算を変えていないかは問わない）の動きで割って、相場・曜日の分を消す。
見るもの: ①広告費1円あたりのクリック ②クリックあたりの購入（Meta 計上） ③粗利÷広告費（Shopify・商品の全部の注文）。
予算を変えていない日を「仮の変更日」にした場合（ふだんの古くなり方）も同じ計算で並べる。12/14（Meta の障害）は前からも後からも外す。"""
import csv, sys, re, math, collections, datetime as dt
R='/home/user/LOOana/'; H=R+'scripts/daily/ic1222/act/'
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read()
g=dict(csv=csv,sys=sys,collections=collections,datetime=dt,SALES=R+'data/daily/daily_sales.csv',AD=R+'data/daily/daily_ad.csv',SNAP=R+'data/budget-snapshots.csv',INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')],g); exec(src[src.index('def _mixed_qty'):src.index('def block(')],g)
PP={n:{r['date']:r for r in g['series'](n)} for n in g['S']}
camp=g['_camp']
D=dt.date.fromisoformat
def sh(d,k): return (D(d)+dt.timedelta(k)).isoformat()
OUT_DAY={'2026-12-14'}
M=collections.defaultdict(lambda:[0.0,0,0,0])   # (商品, 日) -> 広告費, 表示, クリック, 購入
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv',encoding='utf-8')):
    n=camp(r['campaign']); a=M[(n,r['date'])]; a[0]+=float(r['cost']); a[1]+=int(r['imp']); a[2]+=int(r['link_clicks']); a[3]+=int(float(r['purchases'] or 0))
prods=sorted({n for n,_ in M if 'カタログ' not in n})
first={}
for n in prods:
    ds=sorted(d for (m,d),v in M.items() if m==n and v[0]>=1000)
    if ds: first[n]=ds[0]
B=collections.defaultdict(lambda:collections.defaultdict(int))
for r in csv.DictReader(open(R+'data/budget-snapshots.csv',encoding='utf-8')):
    if re.fullmatch(r'\d{4}-\d\d-\d\d',r['snapshot_date']): B[r['snapshot_date']][camp(r['campaign'])]+=int(r['daily_budget'])
def bud(n,d): k=sh(d,1); return B[k].get(n,0) if k in B else None
out=[]
def P(s=''): out.append(s); print(s)
def agg(n,days):
    t=[0.0,0,0,0]; gp=0.0
    for d in days:
        v=M.get((n,d))
        if v:
            for i in range(4): t[i]+=v[i]
        r=PP.get(n,{}).get(d)
        if r: gp+=r['sales']-(r['cost'] or 0)
    return t+[gp]
def rest(n,days):
    t=[0.0,0,0,0,0.0]
    for m in prods:
        if m==n: continue
        a=agg(m,days)
        for i in range(5): t[i]+=a[i]
    return t
allday=[(dt.date(2026,7,19)+dt.timedelta(k)).isoformat() for k in range((dt.date(2026,12,19)-dt.date(2026,7,19)).days+1)]
WIN={'A(前3日)':(3,1),'C(前14〜4日)':(14,4),'B(前21〜8日)':(21,8)}
def ev(n,d,kind):
    b1,b0=bud(n,d),bud(n,sh(d,-1))
    if not b1 or not b0: return None
    if n not in first or (D(d)-D(first[n])).days+1<15: return None
    r=b1/b0
    if kind=='none':
        if any(bud(n,sh(d,k)) != b0 for k in range(-3,4)): return None
        post=[sh(d,k) for k in range(0,4)]
    else:
        if abs(math.log(r))<math.log(1.10): return None
        post=[]
        for k in range(0,7):
            dd=sh(d,k)
            if dd>'2026-12-21' or bud(n,dd)!=b1: break
            post.append(dd)
    post=[x for x in post if x not in OUT_DAY]
    if len(post)<2: return None
    e=dict(n=n,d=d,r=r,post=post,res={})
    p=agg(n,post); po=rest(n,post)
    if p[2]<20 or p[0]<4000: return None
    e['p']=p
    for w,(a,b) in WIN.items():
        pre=[sh(d,-k) for k in range(a,b-1,-1)]; pre=[x for x in pre if x not in OUT_DAY]
        q=agg(n,pre); qo=rest(n,pre)
        nd=sum(1 for x in pre if (n,x) in M and M[(n,x)][0]>=1000)
        if nd<len(pre)*0.7 or q[2]<60 or q[3]<5: return None
        e['res'][w]=dict(sp=(p[0]/len(post))/(q[0]/len(pre)),
            cpc_exp=q[2]/q[0]*((po[2]/po[0])/(qo[2]/qo[0])),            # 1円あたりクリックの見込み
            cvr_exp=q[3]/q[2]*((po[3]/po[2])/(qo[3]/qo[2])),            # クリックあたり購入の見込み
            roas_exp=q[4]/q[0]*((po[4]/po[0])/(qo[4]/qo[0])))           # 粗利÷広告費の見込み
    return e
def pool(E,w):
    clk=sum(e['p'][2] for e in E); clkx=sum(e['p'][0]*e['res'][w]['cpc_exp'] for e in E)
    pu=sum(e['p'][3] for e in E); pux=sum(e['p'][2]*e['res'][w]['cvr_exp'] for e in E)
    gp=sum(e['p'][4] for e in E); gpx=sum(e['p'][0]*e['res'][w]['roas_exp'] for e in E)
    sp=math.exp(sum(math.log(e['res'][w]['sp'])*e['p'][0] for e in E)/sum(e['p'][0] for e in E))
    return clk/clkx,pu/pux,gp/gpx,sp,pu
import random
def boot(E,w,i,N=400):
    random.seed(1); v=[]
    for _ in range(N):
        S=[random.choice(E) for _ in E]; v.append(pool(S,w)[i])
    v.sort(); return v[int(N*.05)],v[int(N*.95)]
def report(lab,E):
    if len(E)<5: P(f'  {lab}: {len(E)}件（少ない）'); return
    P(f"  {lab}: {len(E)}件・予算 ×{math.exp(sum(math.log(e['r']) for e in E)/len(E)):.2f}・後の日数 {sum(len(e['post']) for e in E)}・後の広告費 {sum(e['p'][0] for e in E)/1e4:,.0f}万円・購入 {sum(e['p'][3] for e in E)}")
    for w in WIN:
        a,b,c,s,_=pool(E,w); l1,h1=boot(E,w,1); l2,h2=boot(E,w,2)
        P(f"     前＝{w}: 広告費/日 ×{s:.2f}｜1円あたりクリック ×{a:.2f}｜クリックあたり購入 ×{b:.2f}（{l1:.2f}〜{h1:.2f}）｜粗利÷広告費 ×{c:.2f}（{l2:.2f}〜{h2:.2f}）")
for span,(s,e_) in {'7/19〜12/19 ぜんぶ':('2026-07-19','2026-12-19'),'10/01〜12/19':('2026-10-01','2026-12-19')}.items():
    P(f'■ {span}')
    E=[]; Z=[]
    for n in prods:
        for d in allday:
            if not (s<=d<=e_): continue
            x=ev(n,d,'chg')
            if x: E.append(x)
            y=ev(n,d,'none')
            if y: Z.append(y)
    report('上げた（+10% 以上）',[e for e in E if e['r']>1]); report('　うち +10〜25%',[e for e in E if 1.0999<=e['r']<1.2501]); report('　うち +25% より大きく',[e for e in E if e['r']>=1.2501])
    report('下げた（−10% 以上）',[e for e in E if e['r']<1]); report('　うち −10〜−22%',[e for e in E if .78<=e['r']<0.9001]); report('　うち −22% より大きく',[e for e in E if e['r']<.78])
    report('変えていない日（仮の変更日）',Z)
    P()
open(H+'marginal_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
