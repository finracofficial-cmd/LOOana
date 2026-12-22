# -*- coding: utf-8 -*-
"""12/22 16時台: 私の決まりのうち「1日の数字」で決めている2つを、過去のデータで確かめる（data/daily だけ）。
A 上げる線の「前日 1.5 以上」: 7日が 1.5 以上の商品×日（10/01〜12/14 の朝・出して11日目以降・前7日とも広告費 2,000円以上）を、前日の倍率で分けて、その朝からの7日の倍率を並べる。
B 4-2（上げたあと最初の終日が 1.25 以下なら戻す）: 予算の合計を 1割以上 上げた日 d（10/01〜12/13）を、最初の終日の倍率で分けて、その次の日からの7日の倍率を並べる。
  最初の終日＝d（その日の終わりの予算が上がっている日）。0時台より後に上げた件が混ざるので、d+1 を最初の終日とした数え方も出す。
12/14（Meta の障害）は外す。同じ商品の続いた日は重なるので、商品の数も出す。粗利÷広告費は商品の全部の注文・決済手数料の前。幅は商品ごとの引き直し 2,000回（80%）。"""
import csv, sys, re, collections, datetime as dt, random, math
R='/home/user/LOOana/'
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read()
g=dict(csv=csv,sys=sys,collections=collections,datetime=dt,SALES=R+'data/daily/daily_sales.csv',AD=R+'data/daily/daily_ad.csv',SNAP=R+'data/budget-snapshots.csv',INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')],g); exec(src[src.index('def _mixed_qty'):src.index('def block(')],g)
PP={n:{r['date']:(r['ad'],r['sales']-(r['cost'] or 0)) for r in g['series'](n)} for n in g['S']}
camp=g['_camp']; D=dt.date.fromisoformat; sh=lambda d,k:(D(d)+dt.timedelta(k)).isoformat(); OUT={'2026-12-14'}
def win(p,ds):
    ds=[d for d in ds if d in p and p[d][0]>=1000 and d not in OUT]; return sum(p[d][0] for d in ds),sum(p[d][1] for d in ds),len(ds)
out=[]; O=lambda s:(out.append(s),print(s))
def show(lab,L):
    if not L: O(f'  {lab}: なし'); return
    a,gp=sum(x['af'] for x in L),sum(x['gf'] for x in L); P=collections.defaultdict(lambda:[0,0])
    for x in L: P[x['n']][0]+=x['af']; P[x['n']][1]+=x['gf']
    K=list(P); random.seed(5); b=[]
    for _ in range(2000):
        s=[P[random.choice(K)] for _ in K]; b.append(sum(v[1] for v in s)/sum(v[0] for v in s))
    b.sort(); up=sum(1 for x in L if x['gf']/x['af']>=1.25)
    O(f"  {lab}: {len(L)}件・{len(K)}商品｜その後の7日の倍率 {gp/a:.2f}（幅 {b[200]:.2f}〜{b[1799]:.2f}）｜1.25 以上だった {up}/{len(L)}件（{up/len(L):.0%}）")
# --- A
rec=[]
for n,p in PP.items():
    t='2026-10-01'
    while t<='2026-12-14':
        pv=[sh(t,-k) for k in range(1,8)]
        if all(d in p and p[d][0]>=2000 for d in pv) and sum(1 for k in range(1,15) if sh(t,-k) in p and p[sh(t,-k)][0]>=1000)>=11 and sh(t,-1) not in OUT:
            a1,g1,_=win(p,pv[:1]); a7,g7,_=win(p,pv); af,gf,k=win(p,[sh(t,i) for i in range(7)])
            if k>=4: rec.append(dict(n=n,t=t,m1=g1/a1,m7=g7/a7,af=af,gf=gf))
        t=sh(t,1)
for since,ttl in (('2026-10-01','10/01〜12/14 の朝'),('2026-11-25','11/25〜12/14 の朝')):
    X=[r for r in rec if r['t']>=since and r['m7']>=1.5]
    O(f'■ A {ttl}: 7日 1.5 以上の商品を、前日の倍率で分ける')
    show('前日も 1.5 以上（＝いま上げる側）',[r for r in X if r['m1']>=1.5]); show('前日 1.25〜1.5（いまは上げない）',[r for r in X if 1.25<=r['m1']<1.5]); show('前日 1.25 未満（いまは上げない）',[r for r in X if r['m1']<1.25])
# --- B
B=collections.defaultdict(lambda:collections.defaultdict(int))
for r in csv.DictReader(open(R+'data/budget-snapshots.csv',encoding='utf-8')):
    if re.fullmatch(r'\d{4}-\d\d-\d\d',r['snapshot_date']): B[r['snapshot_date']][camp(r['campaign'])]+=int(r['daily_budget'])
bud=lambda n,d: B[sh(d,1)].get(n,0) if sh(d,1) in B else None
first={}
for n,p in PP.items():
    ds=sorted(d for d,v in p.items() if v[0]>=1000)
    if ds: first[n]=ds[0]
for lag in (0,1):
    ev=[]
    for n,p in PP.items():
        d='2026-10-01'
        while d<='2026-12-13':
            b1,b0=bud(n,d),bud(n,sh(d,-1)); j=sh(d,lag)
            if b1 and b0 and b1>=b0*1.10 and j in p and p[j][0]>=2000 and j not in OUT:
                af,gf,k=win(p,[sh(j,i) for i in range(1,8)]); a7,g7,k7=win(p,[sh(d,-i) for i in range(1,8)])
                if k>=3 and k7>=3: ev.append(dict(n=n,d=d,r1=p[j][1]/p[j][0],af=af,gf=gf,m7=g7/a7,age=(D(d)-D(first[n])).days+1))
            d=sh(d,1)
    O(f'■ B 予算を上げた件（10/01〜12/13・最初の終日＝上げた日{"の次の日" if lag else ""}）{len(ev)}件')
    show('最初の終日 1.25 以下（＝4-2 で戻す側）',[e for e in ev if e['r1']<=1.25]); show('最初の終日 1.25 より上（＝そのまま）',[e for e in ev if e['r1']>1.25])
    show('　うち上げる前の7日が 1.25 以上｜1.25 以下だった',[e for e in ev if e['r1']<=1.25 and e['m7']>=1.25]); show('　うち上げる前の7日が 1.25 以上｜1.25 より上',[e for e in ev if e['r1']>1.25 and e['m7']>=1.25])
    show('　出して14日以内の商品｜1.25 以下',[e for e in ev if e['r1']<=1.25 and e['age']<=14]); show('　出して14日以内の商品｜1.25 より上',[e for e in ev if e['r1']>1.25 and e['age']<=14])
open('oneday_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
