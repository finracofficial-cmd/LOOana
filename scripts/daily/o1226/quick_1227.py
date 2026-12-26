# -*- coding: utf-8 -*-
"""12/27 朝: 商品単位の倍率（自分の広告費＋カタログの額）と、広告どうし（印つき）の倍率。昨日 12/26｜7日 12/20〜26"""
import json,re,csv,pickle,collections,io,contextlib
B='scripts/daily/o1226/'
g={}
with contextlib.redirect_stdout(io.StringIO()):
    src=open('scripts/daily/w1224.py').read()
    try: exec(src,g)
    except BaseException as e: g['ERR']=e
C2P={c:p for p,c in g['MAP'].items()}
for p,cs in g['MULTI'].items():
    for c in cs: C2P[c]=p
C2P['かかとアップインソール']='かかとアップインソール'; C2P['高見えレザーヘッドレストフックv6']='高見えレザーヘッドレストフック'
rp=pickle.load(open('/tmp/rep1224w.pkl','rb')); COST=dict(rp['COST']); COST.update({'ナノガラス脱毛パッド':749,'かかとアップインソール':700,'クリップ式ソーラーセンサーライト':1550,'高見えレザーヘッドレストフック':732})
PRICE=dict(rp['PRICE'])
short=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','').strip()
s=open('scripts/start_here.py').read(); i=s.index('ALIAS = {'); ns={}; exec(s[i:s.index('\n# 印つきの注文',i)],ns)
CAT='6966272711008'
AD={}   # ad_id -> (campaign,adset,ad)
AS=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0,0])) # window->ad_id
for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')):
    AD[r['ad_id']]=(r['campaign'],r['adset'],r['ad'])
    if '2026-12-20'<=r['date']<='2026-12-24':
        a=AS['d7'][r['ad_id']]; a[0]+=float(r['cost']); a[1]+=int(float(r['imp'])); a[2]+=int(float(r['link_clicks'])); a[3]+=int(float(r['video_3s']))
raw=json.load(open(B+'meta_adv_1226_raw.json'))['data']['data']
rows=list(csv.reader(raw.splitlines()))
h=rows[0]
n=lambda x: float(x) if x not in ('','null',None) else 0
for r in rows[1:]:
    if len(r)<12: continue
    # date,campaign,adset,ad,ad_id,cost,imp,clicks,lpv,atc,purchase,video
    aid=r[4]; AD[aid]=(r[1],r[2],r[3])
    for w in (('d1','d7') if '2026-12-26' in r[0] else ('d7',)):
        a=AS[w][aid]; a[0]+=n(r[5]); a[1]+=int(n(r[6])); a[2]+=int(n(r[7])); a[3]+=int(n(r[11]))
CAMP={r['utm_campaign']:None for r in csv.DictReader(open('data/daily/daily_utm_content.csv',encoding='utf-8'))}
# カタログの商品別
CATP={}
for w,f in (('d1','catalog_pid_d1_raw.json'),('d7','catalog_pid_d7_raw.json')):
    c=collections.Counter()
    for l in json.load(open(B+f))['data']['data'].splitlines()[1:]:
        m=re.match(r'\s*"?\d+, (.*?)"?,([\d.]+),(\d+),(\d+|null)\s*$',l)
        if not m: print('カタログ読めない',l[:80]); continue
        c[short(m.group(1))]+=float(m.group(2))
    CATP[w]=c
D=json.load(open(B+'view_1226_raw.json'))['data']
res={}
al=ns['ALIAS']
def adof(x): 
    v=al.get(x); 
    return v if v else x
for w in ('d1','d7'):
    P=collections.defaultdict(lambda:[0,0,0]); T=collections.defaultdict(lambda:[0,0,0]); ca=[0,0,0]; own=collections.defaultdict(float)
    for r in D[w]['tableData']['rows']:
        t=short(r['product_title'] or '')
        gs=n(r['gross_sales']); dc=n(r['discounts']); 
        if not t: continue
        if 'VIP' in (r['product_title'] or ''): continue
        pr=PRICE.get(t); q=n(r['net_items_sold'])
        if t in ('4-in-1マルチクリーナー',): q=round(gs/6980)
        c=0 if '優先配送' in t else COST.get(t)
        if t=='壁掛けディスペンサー': c=2604 if round(gs/q)==6980 else 2114
        if c is None: print('原価なし',t,gs,q); c=0
        gp=gs+dc-c*q; k=[q,gs+dc,gp]
        if '優先配送' in t: k[0]=0
        for j in range(3): P[t][j]+=k[j]
        uc=r['order_utm_content'] or ''; cm=r['order_utm_campaign'] or ''
        if cm==CAT: 
            for j in range(3): ca[j]+=k[j]
        elif uc: 
            for j in range(3): T[uc][j]+=k[j]
    res[w]=(P,T,ca)
OWN={w:collections.Counter() for w in ('d1','d7')}
for w in OWN:
    for a,v in AS[w].items():
        c=AD[a][0]; p=C2P.get(c)
        if 'カタログ' in c: OWN[w]['カタログ']+=v[0]
        else:
            if p is None: p=c if c in COST else '??'+c
            OWN[w][p]+=v[0]
tot={}
for w in ('d1','d7'):
    P=res[w][0]; tot[w]=(sum(v[1] for v in P.values()),sum(v[2] for v in P.values()),sum(OWN[w].values()))
    a=tot[w]; print(w,'実売',round(a[0]),'粗利',round(a[1]),'広告費',round(a[2]),'倍率',f'{a[1]/a[2]:.2f}','利益',round(a[1]-a[2]))
print('--- 商品: 昨日 個 売上 自広告 カタログ 倍率 利益 ｜7日 個 広告計 倍率 利益')
ps=sorted([p for p in OWN['d7'] if p!='カタログ'],key=lambda p:-(res['d7'][0][p][2]-OWN['d7'][p]))
for p in ps:
    o=[]
    for w in ('d1','d7'):
        q,sl,gp=res[w][0][p]; ad=OWN[w][p]; ct=sum(v for k,v in CATP[w].items() if k==p); t=ad+ct
        o.append(f"{q:.0f}個 {sl:.0f} 広{ad:.0f}+カ{ct:.0f} {gp/t if t else 0:.2f} {gp-t:+.0f}")
    print(p,'|',' | '.join(o))
print('--- カタログ印つき')
for w in ('d1','d7'):
    c=res[w][2]; print(w,c[0],round(c[1]),round(c[2]),round(OWN[w]['カタログ']),f"{c[2]/OWN[w]['カタログ']:.2f}")
print('ALIAS例',list(al.items())[:2])
json.dump({w:{k:v for k,v in res[w][1].items()} for w in res},open('/tmp/tag1226.json','w'))
print('--- 広告 1人 CTR 押 注文個 倍率')
def key(uc):
    v=al.get(uc)
    return v
for a in sorted(AS['d1'],key=lambda a:-AS['d1'][a][0]):
    o=[]
    for w in ('d1','d7'):
        co,im,cl,v3=AS[w][a]; q=gp=0
        for uc,k in res[w][1].items():
            v=al.get(uc)
            if uc==a or v==a or (isinstance(v,(tuple,list)) and tuple(v)[:3]==AD[a][:len(tuple(v)[:3])]) : q+=k[0]; gp+=k[2]
        o.append(f"広{co:.0f} 人{cl} {co/cl if cl else 0:.0f}円 CTR{cl/im*100 if im else 0:.1f} 押{cl/v3*100 if v3 else 0:.1f} {q:.0f}個 {gp/co if co else 0:.2f}")
    print(AD[a][0][:16],AD[a][1][-8:],AD[a][2][:8],'|',' | '.join(o))
