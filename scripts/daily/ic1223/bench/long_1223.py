# -*- coding: utf-8 -*-
"""12/23: 何日分の数字を見れば、次の7日の倍率（印つき）を当てられるか。次の7日の始まり＝11/18〜12/16 の5週（前に28日とれる週だけ）。同じ週の中での順位で比べる（時期の下がりを除く）"""
import sys; sys.path.insert(0,'scripts/daily/ic1223/bench')
import collections,csv,datetime,math
exec(open('scripts/daily/ic1223/bench/bench_1223.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])
out.clear()
MD=collections.defaultdict(lambda:[0,0,0,0]); UD=collections.defaultdict(lambda:[0,0])
for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')):
    if r['date']>='2026-10-30' and r['date']<='2026-12-22':
        x=MD[(r['campaign'],r['adset'],r['date'])]; x[0]+=float(r['cost']); x[1]+=int(r['imp'] or 0); x[2]+=int(r['link_clicks'] or 0); x[3]+=int(r['video_3s'] or 0)
for r in csv.DictReader(open('data/daily/daily_utm_content.csv',encoding='utf-8')):
    k=AID.get(r['utm_content']) or ALIAS.get(r['utm_content'])
    if k and r['date']<='2026-12-22': x=UD[k+(r['date'],)]; x[0]+=int(r['orders']); x[1]+=int(r['gross'])-int(r['disc'])
def w(k,a,b):
    m=[0,0,0,0]; u=[0,0]; d=a
    while d<=b:
        s=d.isoformat()
        for i,v in enumerate(MD.get(k+(s,),(0,0,0,0))): m[i]+=v
        for i,v in enumerate(UD.get(k+(s,),(0,0))): u[i]+=v
        d+=datetime.timedelta(days=1)
    gp=u[1]*mr(C2P.get(k[0],k[0])); return dict(cost=m[0],imp=m[1],clk=m[2],v=m[3],o=u[0],gp=gp)
KS={k[:2] for k in MD if not k[0].startswith('カタログ') and mr(C2P.get(k[0],k[0]))}
one=datetime.timedelta(days=1); rows=[]
for s in range(5):
    a=datetime.date(2026,11,18)+datetime.timedelta(days=7*s); b=a+datetime.timedelta(days=6)
    for k in KS:
        n=w(k,a,b); p7=w(k,a-7*one,a-one); p14=w(k,a-14*one,a-one); p28=w(k,max(datetime.date(2026,10,30),a-28*one),a-one)
        if n['clk']<80 or p7['clk']<80: continue
        r={'wk':s,'k':k,'y':n['gp']/n['cost'],'cost':n['cost'],'gp':n['gp']}
        for lb,q in (('7日',p7),('14日',p14),('28日',p28)):
            r['倍率 '+lb]=q['gp']/q['cost']; r['買う割合 '+lb]=q['o']/q['clk']; r['1人呼ぶ値段 '+lb]=-q['cost']/q['clk']; r['残る粗利 '+lb]=q['gp']/q['clk']
        r['CTR 7日']=p7['clk']/p7['imp']; r['見た人が押す 7日']=p7['clk']/p7['v']
        r['28日の残る粗利 ÷ 7日の1人呼ぶ値段']=(p28['gp']/p28['clk'])/(p7['cost']/p7['clk']); r['14日の残る粗利 ÷ 7日の1人呼ぶ値段']=(p14['gp']/p14['clk'])/(p7['cost']/p7['clk'])
        rows.append(r)
P(f'組 {len(rows)}（{len({r["k"] for r in rows})}広告セット・5週）')
def rel(key):   # 週の中の順位を 0〜1 に
    z={}
    for s in range(5):
        q=[i for i,r in enumerate(rows) if r['wk']==s]; rk=rank([rows[i][key] for i in q])
        for i,t in zip(q,rk): z[i]=t/(len(q)-1)
    return [z[i] for i in range(len(rows))]
Y=rel('y')
def pear(x,y):
    n=len(x); mx=sum(x)/n; my=sum(y)/n; return sum((a-mx)*(b-my) for a,b in zip(x,y))/math.sqrt(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))
P('指標（前の期間）｜次の7日の倍率との相関（同じ週の中の順位・＋ほど当たる）｜下の半分 → 上の半分の、次の7日の倍率')
for key in [k for k in rows[0] if k not in('wk','k','y','cost','gp')]:
    X=rel(key); lo=[r for r,x in zip(rows,X) if x<.5]; hi=[r for r,x in zip(rows,X) if x>=.5]; f=lambda q:sum(r['gp'] for r in q)/sum(r['cost'] for r in q)
    P(f"  {key}{'（安いほど＋）' if '1人呼ぶ' in key and '÷' not in key else ''}｜{pear(X,Y):+.2f}｜{f(lo):.2f} → {f(hi):.2f}")
P(f'  ※ {len(rows)}組なら、±{2/math.sqrt(len(rows)):.2f} までは偶然でも出る')
P('28日（10/30〜）の倍率ごとの、次の7日')
for lo,hi in ((0,1),(1,1.25),(1.25,1.5),(1.5,9)):
    q=[r for r in rows if lo<=r['倍率 28日']<hi]
    if q: c=sum(r['cost'] for r in q); P(f"  {lo}〜{hi}: {len(q)}組・次の7日 {sum(r['gp'] for r in q)/c:.2f}・1.0 未満 {sum(r['y']<1 for r in q)}/{len(q)}")
# 注文数の少なさだけで、7日の倍率がどれだけぶれるか
o=sorted(w(r['k'],datetime.date(2026,11,18)+datetime.timedelta(days=7*r['wk']),datetime.date(2026,11,24)+datetime.timedelta(days=7*r['wk']))['o'] for r in rows)
P(f'7日の印つきの注文: 真ん中 {o[len(o)//2]}件（下から4分の1 {o[len(o)//4]}・上から4分の1 {o[3*len(o)//4]}）→ 注文の数だけで ±{1/math.sqrt(o[len(o)//2]):.0%} ぶれる')
open('scripts/daily/ic1223/bench/long_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
