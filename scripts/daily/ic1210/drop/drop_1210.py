# -*- coding: utf-8 -*-
"""12/10 ユーザー「ここ最近急落してる要因を深く分析して欲しい」
直前（11/26〜12/06・11日）と直近（12/07〜12/09・3日）、週（11/26〜12/02 ↔ 12/03〜12/09）で、店の利益の差を
量（広告費）／1注文の粗利／注文÷クリック／1人呼ぶ値段（CPM・クリック率）に分け、商品ごとの差も同じ形で分ける。
売上・原価・広告費は w1209.py と同じ積み上げ（data/daily の実測）。注文・来訪は Shopify（shop_1410_raw.json）、クリックは Meta（o1209 の取得）。"""
import json, collections, math, os, io, contextlib, re, sys
ROOT='/home/user/LOOana'; HERE=os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
ns={'__name__':'w1209'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('scripts/daily/w1209.py',encoding='utf-8').read(), ns)
S,AD,agg,A,CAT,ACCT,WIN,MAP,MULTI=(ns[k] for k in ('S','AD','agg','A','CAT','ACCT','WIN','MAP','MULTI'))
ALLD=ns['ALLD']
sh=json.load(open(os.path.join(HERE,'shop_1410_raw.json')))['data']
ORD={r['day']:int(r['orders']) for r in sh['o']['tableData']['rows']}
M={}
for l in open('scripts/daily/o1209/meta_acct_daily_1004_1209.txt'):
    if l[0]=='#': continue
    x=l.strip().split(','); M[x[0]]=dict(zip(('cost','imp','reach','clk','lpv','atc','pur'),map(float,x[1:])))
def rng(a,b): return [d for d in ALLD if a<=d<=b]
WINS={'基準 11/12〜25':rng('2026-11-12','2026-11-25'),'前 11/26〜12/06':rng('2026-11-26','2026-12-06'),'直近 12/07〜09':rng('2026-12-07','2026-12-09'),
      '週 11/26〜12/02':rng('2026-11-26','2026-12-02'),'週 12/03〜12/09':rng('2026-12-03','2026-12-09'),'12/04〜06':rng('2026-12-04','2026-12-06')}
for k,v in WINS.items(): WIN[k]=v
out=[]
def P(*a): out.append(' '.join(str(x) for x in a))
R={}
for k,days in WINS.items():
    N,DC,Q,K=agg(days,k); sal=sum(N.values()); cst=sum(K.values()); ad=ACCT(days); n=len(days)
    o=sum(ORD[d] for d in days); clk=sum(M[d]['clk'] for d in days); imp=sum(M[d]['imp'] for d in days); mc=sum(M[d]['cost'] for d in days)
    assert abs(mc-ad)<=max(2,ad*0.001),(k,mc,ad)   # 古い日は Meta の取り直しと CSV が数十円ずれる（0.1% 以内）
    gp=sal-cst
    R[k]=dict(n=n,sal=sal,gp=gp,ad=ad,prof=gp-ad,o=o,clk=clk,imp=imp,N=N,K=K,days=days)
P('■ 店全体（1日あたり）')
P('窓 | 広告費 | 売上 | 粗利 | 利益 | 倍率 | 注文 | 1注文の粗利 | 注文÷クリック | 1人呼ぶ値段 | CPM | クリック率')
for k,r in R.items():
    n=r['n']
    P(k,'|',f"{r['ad']/n:,.0f}",'|',f"{r['sal']/n:,.0f}",'|',f"{r['gp']/n:,.0f}",'|',f"{r['prof']/n:,.0f}",'|',f"{r['gp']/r['ad']:.3f}",'|',f"{r['o']/n:.1f}",'|',f"{r['gp']/r['o']:,.0f}",'|',f"{r['o']/r['clk']*100:.2f}%",'|',f"{r['ad']/r['clk']:.1f}",'|',f"{r['ad']/r['imp']*1000:,.0f}",'|',f"{r['clk']/r['imp']*100:.2f}%")
def decomp(a,b,lbl):
    A_,B_=R[a],R[b]
    pa=A_['prof']/A_['n']; pb=B_['prof']/B_['n']
    ma=A_['gp']/A_['ad']; mb=B_['gp']/B_['ad']; sa=A_['ad']/A_['n']; sb=B_['ad']/B_['n']
    vol=(sb-sa)*(ma-1); eff=sb*(mb-ma)
    f={'1注文の粗利':(B_['gp']/B_['o'])/(A_['gp']/A_['o']),'注文÷クリック':(B_['o']/B_['clk'])/(A_['o']/A_['clk']),
       'CPM（逆）':(A_['ad']/A_['imp'])/(B_['ad']/B_['imp']),'クリック率':(B_['clk']/B_['imp'])/(A_['clk']/A_['imp'])}
    lt=sum(math.log(v) for v in f.values()); assert abs(math.exp(lt)-mb/ma)<1e-9
    P(f"\n■ {lbl}: 利益/日 {pa:,.0f} → {pb:,.0f}（差 {pb-pa:+,.0f}）＝ 量の分 {vol:+,.0f} ＋ 倍率の分 {eff:+,.0f}（倍率 {ma:.3f} → {mb:.3f}・×{mb/ma:.3f}）")
    for k,v in f.items(): P(f"   {k} ×{v:.3f} → 倍率の分のうち {eff*math.log(v)/lt if lt else 0:+,.0f}")
decomp('前 11/26〜12/06','直近 12/07〜09','直前11日 → 直近3日')
decomp('週 11/26〜12/02','週 12/03〜12/09','前の週 → この週')
decomp('12/04〜06','直近 12/07〜09','12/04〜06 → 12/07〜09')
decomp('基準 11/12〜25','直近 12/07〜09','11/12〜25 → 直近3日')
# 日ごと
P('\n■ 日ごと: 日付 | 広告費 | 利益 | 倍率 | 注文 | 1注文の粗利 | 注文÷クリック | 1人呼ぶ値段 | CPM | クリック率')
for d in rng('2026-11-26','2026-12-09'):
    WIN['d_'+d]=[d]; N,DC,Q,K=agg([d],'d_'+d); gp=sum(N.values())-sum(K.values()); ad=ACCT([d]); m=M[d]
    P(d,'|',f"{ad:,.0f}",'|',f"{gp-ad:,.0f}",'|',f"{gp/ad:.2f}",'|',ORD[d],'|',f"{gp/ORD[d]:,.0f}",'|',f"{ORD[d]/m['clk']*100:.2f}%",'|',f"{ad/m['clk']:.0f}",'|',f"{ad/m['imp']*1000:,.0f}",'|',f"{m['clk']/m['imp']*100:.2f}%")
# 商品ごと
camp2p={}
for n,c in MAP.items(): camp2p[c]=n
for n,cs in MULTI.items():
    for c in cs: camp2p[c]=n
CLK=collections.defaultdict(lambda: collections.defaultdict(float)); ADC=collections.defaultdict(lambda: collections.defaultdict(float))
for l in open('scripts/daily/o1209/ad_level_1026_1209.txt',encoding='utf-8'):
    if l[0]=='#' or l.startswith('date'): continue
    x=l.rstrip('\n').split(',')
    c=x[1]; p='カタログ' if 'カタログ' in c else camp2p.get(c, c)
    CLK[p][x[0]]+=float(x[6]); ADC[p][x[0]]+=float(x[4])
PO=collections.defaultdict(lambda: collections.defaultdict(int))
def short(t):
    m=re.search(r'LOOTY\s*([^【]+)',t or ''); return m.group(1).strip() if m else (t or '')
for r in sh['po']['tableData']['rows']:
    PO[short(r['product_title'])][r['day']]+=int(r['orders'])
def prod(n,k):
    r=R[k]; days=r['days']; nd=r['n']
    sal=r['N'].get(n,0); cst=r['K'].get(n,0); ad=A(days,n) if n!='カタログ' else CAT(days)
    clk=sum(CLK[n].get(d,0) for d in days); o=sum(PO[n].get(d,0) for d in days)
    if n=='カタログ': sal=cst=0
    return dict(sal=sal/nd,gp=(sal-cst)/nd,ad=ad/nd,prof=(sal-cst-ad)/nd,clk=clk/nd,o=o/nd)
names=set()
for k in ('前 11/26〜12/06','直近 12/07〜09'):
    names|={n for n in R[k]['N'] if R[k]['N'][n]}
    names|={n for n in MAP if A(R[k]['days'],n)>0}
    names|={n for n in MULTI if A(R[k]['days'],n)>0}
names.discard('VIP特典（無料優先配送＋次回1,000円OFFクーポン）')
rows=[]
for n in names:
    a=prod(n,'前 11/26〜12/06'); b=prod(n,'直近 12/07〜09'); rows.append((b['prof']-a['prof'],n,a,b))
rows.append((None,'カタログ',prod('カタログ','前 11/26〜12/06'),prod('カタログ','直近 12/07〜09')))
P('\n■ 商品ごと（1日あたり・直前11日 → 直近3日）: 差 | 利益 | 広告費 | クリック | 注文（Shopify・その商品を含む注文） | 1人呼ぶ値段 | 注文÷クリック | 倍率')
tot=0
for dlt,n,a,b in sorted([x for x in rows if x[0] is not None],key=lambda x:x[0]):
    tot+=dlt
    def f(x): return f"{x['prof']:+,.0f}｜{x['ad']:,.0f}｜{x['clk']:.0f}｜{x['o']:.1f}｜{(x['ad']/x['clk'] if x['clk'] else 0):.0f}円｜{(x['o']/x['clk']*100 if x['clk'] else 0):.2f}%｜{(x['gp']/x['ad'] if x['ad'] else 0):.2f}"
    if abs(dlt)<300 and a['ad']<500 and b['ad']<500: continue
    P(f"{n}: 差 {dlt:+,.0f}  前 {f(a)}  → 直近 {f(b)}")
c=[x for x in rows if x[1]=='カタログ'][0]
P(f"カタログ全部（テスト）広告費/日 {c[2]['ad']:,.0f} → {c[3]['ad']:,.0f}（差 {-(c[3]['ad']-c[2]['ad']):+,.0f}）")
tot+=-(c[3]['ad']-c[2]['ad'])
P('商品の差の合計（カタログの広告費を含む）',f"{tot:+,.0f}",'↔ 店の差',f"{R['直近 12/07〜09']['prof']/3-R['前 11/26〜12/06']['prof']/11:+,.0f}")
open(os.path.join(HERE,'drop_1210.txt'),'w',encoding='utf-8').write('\n'.join(out)+'\n')
print('\n'.join(out))
