"""12/26（土）11:1x ユーザー「昨日と比べて悪いけど普通くらいか、もしやcpmやすい？」: 0〜10時台どうし＋今日の商品別（途中）"""
import json,re,pickle,math
S=json.load(open('shop_1110_raw.json'))['data']; R=lambda k:S[k]['tableData']['rows']
M={}
for l in json.load(open('meta_h10_raw.json'))['data']['data'].splitlines()[1:]:
    d,c,i,k=l.strip().split(','); M[d]=(float(c),int(i),int(k))
H={r['day']:[int(r[x]) for x in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')] for r in R('hz')}
T={r['day']:(int(r['orders']),float(r['gross_sales'])+float(r['discounts'])) for r in R('tz')}
le=lambda k,m:sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
out=[]
def row(n,ds):
    c=sum(M[d][0] for d in ds);i=sum(M[d][1] for d in ds);k=sum(M[d][2] for d in ds);N=len(ds)
    h=[sum(H[d][j] for d in ds) for j in range(4)];o=sum(T[d][0] for d in ds);s=sum(T[d][1] for d in ds)
    out.append(f"{n}｜CPM {c/i*1000:,.0f}｜CTR {k/i:.2%}｜1人 {c/k:.0f}円｜広告費/日 {c/N:,.0f}｜来訪/日 {h[0]/N:.0f}｜カート {h[1]/h[0]:.1%}｜CVR {h[3]/h[0]:.2%}｜注文/日 {o/N:.1f}｜売上÷広告費 {s/c:.2f}｜1件売る広告費 {c/o:,.0f}")
    return h,o
WE=['2026-12-%02d'%d for d in (5,6,12,13,19,20)]
row('12/26',['2026-12-26']);row('12/25',['2026-12-25']);h,o=row('土日6日',WE);row('土日12/19-20',WE[4:]);row('土日12/5-13',WE[:4])
for d in WE+['2026-12-21','2026-12-22','2026-12-23','2026-12-24']: row(d[5:],[d])
v,ct,_,b=H['2026-12-26']
for nm,x,r in (('カート',ct,h[1]/h[0]),('買った人',b,h[3]/h[0]),('注文',T['2026-12-26'][0],o/h[0])): out.append(f"{nm} 見込み {v*r:.1f} → {x}（この数以下 {le(x,v*r):.0%}）")
COST=dict(pickle.load(open('/tmp/rep1224w.pkl','rb'))['COST']); COST.update({'ナノガラス脱毛パッド':749,'かかとアップインソール':700,'クリップ式ソーラーセンサーライト':1550})
P={}
for r in R('pz'):
    t=r['product_title'] or ''
    if not t or 'VIP' in t or '優先' in t: continue
    n=re.sub(r'【.*?】','',t).replace('LOOTY','').strip(); n=re.sub(r'\s+$','',n)
    q=int(r['net_items_sold']); s=float(r['gross_sales'])+float(r['discounts']); P[n]=[int(r['orders']),q,s,s-q*COST[n]]
A={}
for l in json.load(open('meta_ads_raw.json'))['data']['data'].splitlines()[1:]:
    f=l.strip().split(','); 
    if f[5]=='null': continue
    n=re.sub(r'(v\d.*|V\d.*)$','',f[0]).strip(); a=A.setdefault(n,[0,0,0]); a[0]+=float(f[4]);a[1]+=int(f[5]);a[2]+=int(f[6])
out.append('商品（0時〜11:1x・途中）')
tot=[0,0,0,0]
for n in sorted(set(P)|set(A),key=lambda n:-(P.get(n,[0,0,0,0])[3]-A.get(n,[0])[0])):
    p=P.get(n,[0,0,0,0]);a=A.get(n,[0,0,0]); tot=[tot[0]+p[0],tot[1]+p[2],tot[2]+p[3],tot[3]+a[0]]
    out.append(f"{n}｜{p[0]}注文{p[1]}個｜粗利 {p[3]:,.0f}｜広告費 {a[0]:,.0f}｜倍率 {p[3]/a[0] if a[0] else 0:.2f}｜{p[3]-a[0]:+,.0f}｜1人 {a[0]/a[2] if a[2] else 0:.0f}円・{a[2]}人｜CPM {a[0]/a[1]*1000 if a[1] else 0:,.0f}")
out.append(f"合計 {tot[0]}｜売上 {tot[1]:,.0f}｜粗利 {tot[2]:,.0f}｜広告費 {tot[3]:,.0f}｜倍率 {tot[2]/tot[3]:.2f}｜{tot[2]-tot[3]:+,.0f}")
open('now_1110.txt','w').write('\n'.join(out)+'\n');print('\n'.join(out))
