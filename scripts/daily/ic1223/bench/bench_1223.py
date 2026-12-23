# -*- coding: utf-8 -*-
"""12/23 16時ごろ ユーザー「結局どの指標をベンチマークにすればいいのか」
広告セット×7日（11/04〜12/22・7週）で、今週の指標 → 来週の倍率（印つきの注文 × 商品の粗利率 ÷ 広告費）をどれだけ当てるか、指標そのものがどれだけ続くか。"""
import io, contextlib, collections, csv, datetime, math, json, os
R='/home/user/LOOana/'; os.chdir(R); out=[]; P=out.append
g={}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1222.py').read(), g)
C2P={}
for p,c in g['MAP'].items(): C2P[c]=p
for p,cs in g['MULTI'].items():
    for c in cs: C2P[c]=p
src=open('scripts/start_here.py',encoding='utf-8').read()
i=src.index('ALIAS = {'); j=src.index('# 印つきの注文（広告セット×日）'); exec(src[i:j])
D0=datetime.date(2026,11,4); WK=[[(D0+datetime.timedelta(days=7*w+d)).isoformat() for d in range(7)] for w in range(7)]
assert WK[-1][-1]=='2026-12-22'
day2w={d:w for w,ds in enumerate(WK) for d in ds}
M=collections.defaultdict(lambda:[0,0,0,0]); AID={}
for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')):
    AID[r['ad_id']]=(r['campaign'],r['adset'])
    if r['date'] in day2w:
        x=M[(r['campaign'],r['adset'],day2w[r['date']])]; x[0]+=float(r['cost']); x[1]+=int(r['imp'] or 0); x[2]+=int(r['link_clicks'] or 0); x[3]+=int(r['video_3s'] or 0)
U=collections.defaultdict(lambda:[0,0]); miss=0
for r in csv.DictReader(open('data/daily/daily_utm_content.csv',encoding='utf-8')):
    if r['date'] not in day2w: continue
    k=AID.get(r['utm_content']) or ALIAS.get(r['utm_content'])
    if not k:
        if r['utm_content'] not in ('','Facebook_UA','link_in_bio','sag_organic'): miss+=int(r['orders'])
        continue
    x=U[k+(day2w[r['date']],)]; x[0]+=int(r['orders']); x[1]+=int(r['gross'])-int(r['disc'])
S=collections.defaultdict(lambda:[0,0,0])
if os.path.exists('scripts/daily/ic1223/bench/shop_adcart_raw.json'):
    D=json.load(open('scripts/daily/ic1223/bench/shop_adcart_raw.json'))['data']
    for a in D.values():
        assert not a['parseErrors'] and (len(a['tableData']['rows'])<1000 or min(int(r['sessions']) for r in a['tableData']['rows'])<=2)   # 来訪の多い順・切れたのは1日1〜2人の行だけ
        for r in a['tableData']['rows']:
            u=r['utm_content']; k=AID.get(u) or ALIAS.get(u)
            if k and r['day'] in day2w:
                x=S[k+(day2w[r['day']],)]
                for n,f in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): x[n]+=int(r[f])
# 商品の粗利率（7週まとめて）
allds=[d for w in WK for d in w]; g['WIN']['bench']=allds; N,DC,Q,K=g['agg'](allds,'bench')
def mr(p): return (N[p]-K[p])/N[p] if N.get(p) else None
T={}
for (c,s,w),(co,im,cl,v) in M.items():
    p=C2P.get(c,c)
    if c.startswith('カタログ') or cl<80 or not mr(p): continue
    o,sl=U.get((c,s,w),[0,0]); se=S.get((c,s,w),[0,0,0]); gp=sl*mr(p)
    T[(c,s,w)]=dict(p=p,cost=co,gp=gp,o=o,clk=cl,cpm=1000*co/im,ctr=cl/im,hook=v/im,push=cl/v if v else 0,cpc=co/cl,cvr=o/cl,gpc=gp/cl,ratio=gp/co,cpo=-(co/o if o else co*2),
        cart=(se[1]/se[0] if se[0]>=60 else None))
def rank(v):
    s=sorted(range(len(v)),key=lambda i:v[i]); q=[0]*len(v); i=0
    while i<len(s):
        j=i
        while j+1<len(s) and v[s[j+1]]==v[s[i]]: j+=1
        for t in range(i,j+1): q[s[t]]=(i+j)/2
        i=j+1
    return q
def cor(x,y):
    x,y=rank(x),rank(y); n=len(x); mx=sum(x)/n; my=sum(y)/n
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/math.sqrt(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))
NM=[('cpm','見せる値段'),('ctr','クリック率（CTR）'),('hook','3秒まで見た'),('push','見た人が押す'),('cpc','1人呼ぶ値段'),('cart','カートに入れる割合'),('cvr','来た人の買う割合（CVR）'),('gpc','来た1人から残る粗利'),('cpo','1件売る広告費（安いほど＋）'),('ratio','倍率')]
if __name__=='__main__':
    A=list(T.values()); prs=[(T[k],T[(k[0],k[1],k[2]+1)]) for k in T if (k[0],k[1],k[2]+1) in T]
    P(f'広告セット×7日 {len(A)}個（{len({k[:2] for k in T})}広告セット・80クリック以上）・今週→来週の組 {len(prs)}個｜印が結びつかなかった注文 {miss}件')
    P('指標｜同じ週の倍率との順位の相関｜来週の倍率との相関｜指標そのものの続き方（今週↔来週）')
    for k,n in NM:
        a=[x for x in A if x[k] is not None]; b=[(x,y) for x,y in prs if x[k] is not None]; c=[(x,y) for x,y in b if y[k] is not None]
        P(f"  {n}｜{cor([x[k] for x in a],[x['ratio'] for x in a]):+.2f}｜{cor([x[k] for x,_ in b],[y['ratio'] for _,y in b]):+.2f}｜{cor([x[k] for x,_ in c],[y[k] for _,y in c]):+.2f}（{len(c)}組）")
    P('今週の指標で半分に分けたときの、来週（広告費で重みづけした倍率｜広告費1万円あたりの利益）')
    for k,n in NM:
        b=sorted([(x,y) for x,y in prs if x[k] is not None],key=lambda q:q[0][k]); h=len(b)//2; r=[]
        for q in (b[:h],b[h:]):
            co=sum(y['cost'] for _,y in q); gp=sum(y['gp'] for _,y in q); r.append(gp/co)
        P(f"  {n}: 低い半分 {r[0]:.2f} ↔ 高い半分 {r[1]:.2f}（差 {r[1]-r[0]:+.2f}）｜分かれ目 {b[h][0][k]:.4g}")
    P('今週の倍率（印つき）ごとの、来週')
    for lo,hi in ((0,1),(1,1.25),(1.25,1.5),(1.5,9)):
        q=[(x,y) for x,y in prs if lo<=x['ratio']<hi]
        if q:
            co=sum(y['cost'] for _,y in q); gp=sum(y['gp'] for _,y in q); P(f"  {lo}〜{hi}: {len(q)}組・来週の倍率 {gp/co:.2f}・広告費1万円あたり {(gp/co-1)*1e4:+,.0f}円・来週 1.0 未満 {sum(y['ratio']<1 for _,y in q)}/{len(q)}")
    P('4つの箱（1人呼ぶ値段 × 来た1人から残る粗利）ではなく、CTR × CVR（それぞれ真ん中で分ける）・同じ週の倍率')
    mc=sorted(x['ctr'] for x in A)[len(A)//2]; mv=sorted(x['cvr'] for x in A)[len(A)//2]; P(f'  真ん中: CTR {mc:.2%}・CVR {mv:.2%}')
    for a,la in ((1,'CTR 高い'),(0,'CTR 低い')):
        for b,lb in ((1,'CVR 高い'),(0,'CVR 低い')):
            q=[x for x in A if (x['ctr']>=mc)==bool(a) and (x['cvr']>=mv)==bool(b)]; co=sum(x['cost'] for x in q); gp=sum(x['gp'] for x in q)
            P(f"  {la}×{lb}: {len(q)}個・倍率 {gp/co:.2f}・1人 {co/sum(x['clk'] for x in q):.0f}円・1.25以上 {sum(x['ratio']>=1.25 for x in q)}/{len(q)}")
    P('倍率 1.5 以上の広告セット×週の CTR・CVR・1人呼ぶ値段の幅')
    q=[x for x in A if x['ratio']>=1.5]
    for k,n in (('ctr','CTR'),('cvr','CVR'),('cart','カート'),('cpc','1人')):
        v=sorted(x[k] for x in q if x[k] is not None); f=(lambda t:f'{t:.0f}円') if k=='cpc' else (lambda t:f'{t:.1%}')
        P(f"  {n}: いちばん低い {f(v[0])}・下から4分の1 {f(v[len(v)//4])}・真ん中 {f(v[len(v)//2])}・上から4分の1 {f(v[3*len(v)//4])}・いちばん高い {f(v[-1])}（{len(v)}個）")
    gpo=sum(x['gp'] for x in A)/sum(x['o'] for x in A); P(f'1注文の粗利（印つき） {gpo:,.0f}円 → 1人呼ぶ値段ごとに要る CVR（倍率 1.25／1.5）')
    for c in (80,100,120,150,200,230): P(f"  {c}円: {1.25*c/gpo:.1%}／{1.5*c/gpo:.1%}（来た {gpo/(1.25*c):.0f}人／{gpo/(1.5*c):.0f}人に1件）")
    open('scripts/daily/ic1223/bench/bench_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
