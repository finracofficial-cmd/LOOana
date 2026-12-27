# -*- coding: utf-8 -*-
"""12/28 朝: 12/27（日）の分析と、MUSE の表の検算。当日 12/27｜前日 12/26｜4日 12/24〜27｜7日 12/21〜27
倍率＝粗利÷広告費（決済手数料の前）。広告セットは印つきの注文（order_utm_content）×実際の原価。商品別は印の無い注文・カタログ経由も入れ、カタログの広告費は按分しない（MUSE と同じ形）。"""
import json,re,csv,pickle,collections,io,contextlib
B='scripts/daily/o1227/'; out=[]
P_=lambda *a: (out.append(' '.join(str(x) for x in a)),print(*a))
g={}
with contextlib.redirect_stdout(io.StringIO()):
    try: exec(open('scripts/daily/w1224.py').read(),g)
    except BaseException as e: g['ERR']=e
C2P={c:p for p,c in g['MAP'].items()}
for p,cs in g['MULTI'].items():
    for c in cs: C2P[c]=p
C2P.update({'かかとアップインソール':'かかとアップインソール','高見えレザーヘッドレストフックv6':'高見えレザーヘッドレストフック','快適マジックインソール v5':'快適マジックインソール','快適マジックインソール v4':'快適マジックインソール','フェイスかっさプレート':'フェイスかっさプレート','バランスケアスリッパv3':'バランスケアスリッパ','クリップ式ソーラーセンサーライト':'クリップ式ソーラーセンサーライト'})
rp=pickle.load(open('/tmp/rep1224w.pkl','rb')); COST=dict(rp['COST'])
COST.update({'ナノガラス脱毛パッド':749,'かかとアップインソール':700,'クリップ式ソーラーセンサーライト':1550,'フェイスかっさプレート':545,'高見えレザーヘッドレストフック':732,'バランスケアスリッパ':1304,'快適マジックインソール':677})
def cost(t,v,gs,q):
    if '優先配送' in t: return 0
    if t=='ナノガラス脱毛パッド': return 757 if v in ('ピュアホワイト','セージグリーン') else 740
    if t=='クリア仕上げガラスクロス': return 757 if '30x30' in v else (717 if 'ブラック' in v else 836)
    if t=='すき間収納シートポケット': return 956 if v.startswith('レッド') else 760
    if t=='防風あったか裏起毛パンツ': return 1338 if v=='グレー / XL' else {'S':1140,'M':1148,'L':1220,'XL':1233,'XXL':1251}[v.split(' / ')[1]]
    if t=='壁掛けディスペンサー': return 2604 if round(gs/q)==6980 else 2114
    return COST[t]
short=lambda t: re.sub(r'【[^】]*】','',t or '').replace('LOOTY','').strip()
s=open('scripts/start_here.py').read(); i=s.index('ALIAS = {'); ns={}; exec(s[i:s.index('\n# 印つきの注文',i)],ns); al=ns['ALIAS']
CAT='6966272711008'; DS=[f'2026-12-{d}' for d in range(21,28)]
W={'当日':DS[6:],'前日':DS[5:6],'4日':DS[3:],'7日':DS,'前4日':DS[2:6]}
AD={}; M=collections.defaultdict(lambda:[0.0]*5); PV=collections.defaultdict(float)
for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')):
    AD[r['ad_id']]=(r['campaign'],r['adset'],r['ad'])
    if r['date'] in DS[:6]:
        for j,k in enumerate(('cost','imp','link_clicks','video_3s','purchases')): M[r['date'],r['ad_id']][j]+=float(r[k] or 0)
d=json.load(open(B+'meta_adv_1227_raw.json'))['data']; F=d['requested_field_ids']
n=lambda x: float(x) if x not in ('','null',None) else 0
for l in d['data'].splitlines()[1:]:
    if not l.strip(): continue
    r=dict(zip(F,next(csv.reader([l.strip()])))); a=r['ad_id']; AD[a]=(r['adcampaign_name'],r['adset_name'],r['ad_name'])
    for j,k in enumerate(('cost','impressions','link_clicks','action_video_view','offsite_conversions_fb_pixel_purchase')): M[DS[6],a][j]+=n(r[k])
S=json.load(open(B+'shop_1227_raw.json'))['data']
Q=collections.defaultdict(lambda:[0,0,0]); T=collections.defaultdict(lambda:[0,0,0,0]); C=collections.defaultdict(lambda:[0,0,0,0])
tot=collections.defaultdict(lambda:[0,0]); miss=set()
adof=lambda u: al.get(u,u)
for r in S['w']['tableData']['rows']:
    t=short(r['product_title']); 
    if not t or t.startswith('VIP'): continue
    gs,dc,q=n(r['gross_sales']),n(r['discounts']),n(r['net_items_sold'])
    if t=='4-in-1マルチクリーナー': q=round(gs/6980)
    if gs==0: continue
    c=cost(t,r['product_variant_title'],gs,q); 
    k=[0 if '優先配送' in t else q,gs+dc,gs+dc-c*q]; D=r['day']; o=n(r['orders'])
    for j in range(3): Q[D,t][j]+=k[j]
    tot[D][0]+=k[1]; tot[D][1]+=k[2]
    if r['order_utm_campaign']==CAT: X=C[D]
    elif r['order_utm_content']: X=T[D,adof(r['order_utm_content'])]
    else: continue
    for j,v in enumerate(k+[o]): X[j]+=v
for r in S['st']['tableData']['rows']: assert abs(tot[r['day']][0]-(n(r['gross_sales'])+n(r['discounts'])))<1,(r['day'],tot[r['day']],r)
Z=collections.defaultdict(lambda:[0,0,0])   # 来訪・カート・購入
for r in S['s']['tableData']['rows']:
    k='CAT' if r['utm_campaign']==CAT else adof(r['utm_content'] or '')
    for j,c in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): Z[r['day'],k][j]+=int(r[c])
key=lambda a: 'CAT' if 'カタログ' in AD[a][0] else (AD[a][0],AD[a][1])
# ALIAS の値が (campaign,adset) の形のときに合わせる
SET=collections.OrderedDict()
for (D,a),v in M.items(): SET.setdefault(key(a),set()).add(a)
def match(k,x): 
    if k=='CAT': return x=='CAT'
    if x in SET[k]: return True
    return isinstance(x,(tuple,list)) and tuple(x)[:2]==k
def agg(k,days):
    m=[sum(M[D,a][j] for D in days for a in SET[k] if (D,a) in M) for j in range(5)]
    if k=='CAT': t=[sum(C[D][j] for D in days) for j in range(4)]
    else: t=[sum(v[j] for (D,x),v in T.items() if D in days and match(k,x)) for j in range(4)]
    z=[sum(v[j] for (D,x),v in Z.items() if D in days and match(k,x)) for j in range(3)]
    return m,t,z
P_('■ 店全体（実売｜粗利｜広告費｜倍率｜利益）')
for w,ds in W.items():
    a=sum(tot[D][0] for D in ds); b=sum(tot[D][1] for D in ds); c=sum(v[0] for (D,_),v in M.items() if D in ds)
    P_(w,round(a),round(b),round(c),f'{b/c:.2f}',round(b-c),'1日',round((b-c)/len(ds)))
P_('■ 広告セット: 当日の広告費 1人 押す% CVR カート 個 倍率 利益｜前日｜4日｜7日 倍率（注文）')
for k in sorted(SET,key=lambda k:-agg(k,W['当日'])[0][0]):
    m,t,z=agg(k,W['当日'])
    if m[0]<1: continue
    q=lambda w:(lambda x:f"{x[1][2]/x[0][0] if x[0][0] else 0:.2f}({x[1][3]:.0f}件)")(agg(k,W[w]))
    P_(k if k=='CAT' else k[1],f"｜{m[0]:.0f} {m[2]:.0f}人 {m[0]/m[2] if m[2] else 0:.0f}円 押{m[2]/m[3]*100 if m[3] else 0:.1f} 来{z[0]} カ{z[1]} 買{z[2]}｜{t[0]:.0f}個 {t[2]/m[0]:.2f} {t[2]-m[0]:+.0f}｜前日{q('前日')}｜4日{q('4日')}｜7日{q('7日')}")
m,t,z=agg('CAT',W['当日'])
for w in ('当日','前日','4日','7日'):
    m,t,z=agg('CAT',W[w]); P_('カタログ',w,'ROAS（印つき）',f'{t[1]/m[0]:.2f}','倍率',f'{t[2]/m[0]:.2f}','利益',round(t[2]-m[0]),'来訪',z)
P_('■ 商品（カタログの広告費は按分なし）個｜実売｜粗利｜広告費｜倍率｜利益 … 当日｜4日｜7日')
OWN=collections.defaultdict(float)
for (D,a),v in M.items():
    c=AD[a][0]; p='カタログ' if 'カタログ' in c else C2P.get(c,c if c in COST else '??'+c); OWN[D,p]+=v[0]
names=set(p for _,p in OWN if p!='カタログ')|set(t for _,t in Q)
def pr(p,w):
    x=[sum(Q[D,p][j] for D in W[w] if (D,p) in Q) for j in range(3)]; a=sum(OWN[D,p] for D in W[w] if (D,p) in OWN); return x,a
for p in sorted(names,key=lambda p:-(pr(p,'当日')[0][2]-pr(p,'当日')[1])):
    if not (pr(p,'当日')[0][1] or pr(p,'当日')[1]): continue
    P_(p,'｜',' ｜ '.join((lambda x,a:f"{x[0]:.0f}個 {x[1]:.0f} 粗{x[2]:.0f} 広{a:.0f} {x[2]/a if a else 0:.2f} {x[2]-a:+.0f}")(*pr(p,w)) for w in ('当日','4日','7日')))
P_('?',[p for p in names if '??' in p])
Y={}
for D in DS: Y[D]=[sum(v[j] for (E,_),v in Z.items() if E==D) for j in range(3)]
P_('■ 来訪・カート・購入（印のある分も無い分も）',{D[5:]:v+[f'{v[1]/v[0]:.2%}',f'{v[2]/v[0]:.2%}'] for D,v in Y.items()})
open(B+'quick_1228.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
