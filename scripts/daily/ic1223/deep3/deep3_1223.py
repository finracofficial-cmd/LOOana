# -*- coding: utf-8 -*-
"""12/23 11時台 ユーザー「もっと深く分析して。つまり何が悪い・どうなる・どうするべき」「この3日の悪さね」
3日＝12/21・22（終日）・23（11:25 ごろまで）。shop3_raw・meta3_raw・data/daily"""
import json, csv, collections, datetime, math, re, io, contextlib
R='/home/user/LOOana/'; out=[]; P=out.append
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1)) if m>0 else 1
D=json.load(open('shop3_raw.json')); D=D.get('data',D); rows=lambda k:D[k]['tableData']['rows']
I=lambda r,k:int(r[k])
HOL={'2026-10-12','2026-11-03','2026-11-23'}; DROP={'2026-12-14'}
wk=lambda d: datetime.date.fromisoformat(d).weekday()>=5 or d in HOL
# ---- 日ごとの利益（商品別）
src=open(R+'scripts/product_tabs.py').read()
g=dict(csv=csv,collections=collections,datetime=datetime,SALES=R+'data/daily/daily_sales.csv',AD=R+'data/daily/daily_ad.csv',SNAP=R+'data/budget-snapshots.csv',INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')],g); exec(src[src.index('def _mixed_qty'):src.index('def block(')],g)
NET=collections.defaultdict(float); CO=collections.defaultdict(float); ADP=collections.defaultdict(float)
for r in csv.DictReader(open(R+'data/daily/daily_sales.csv')): NET[(r['date'],r['name'])]+=int(r['gross'])-int(r['disc'])
for n in g['S']:
    for r in g['series'](n): CO[(r['date'],n)]+=r['cost'] or 0
camp=lambda c: '快適マジックインソール' if c.startswith('快適マジックインソール') else re.sub(r'\s*[vV]\d+(-\d+)?$','',g['_camp'](c)).strip()
for r in csv.DictReader(open(R+'data/daily/daily_ad.csv')): ADP[(r['date'],camp(r['campaign']))]+=float(r['cost'])
# 12/23 途中
nm=lambda t: re.sub(r'^LOOTY\s*','',re.sub(r'【.*?】','',t)).strip()
COST=g['COST']
for r in rows('prod'):
    if not r['product_title']: continue
    n=nm(r['product_title']); c=COST[n]
    if not isinstance(c,(int,float)): c=c.get(r['product_variant_title']) if isinstance(c,dict) else None
    if c is None: c={'ナノガラス脱毛パッド':740}[n]
    NET[('2026-12-23',n)]+=I(r,'gross_sales')+I(r,'discounts'); CO[('2026-12-23',n)]+=c*I(r,'net_items_sold')
M=collections.defaultdict(lambda:[0,0,0])
for l in json.load(open('meta3_raw.json'))['data']['data'].splitlines()[1:]:
    p=l.strip().split(','); d=p[0]; cost,imp,clk=(float(x) if x!='null' else 0 for x in p[-5:-2]); c=','.join(p[1:-5]).strip('"')
    for i,x in enumerate((cost,imp,clk)): M[(d,camp(c))][i]+=x
    if d=='2026-12-23': ADP[(d,camp(c))]+=cost
T3=['2026-12-21','2026-12-22','2026-12-23']; PW=['2026-12-15','2026-12-16','2026-12-17','2026-12-18']
names={n for (d,n) in list(NET)+list(ADP) if d in T3}
def tot(days,n=None):
    f=lambda X: sum(v for (d,m),v in X.items() if d in days and (n is None or m==n))
    s,c,a=f(NET),f(CO),f(ADP); return s,c,a,s-c-a
P('① お金: 日ごと')
for d in ['2026-12-19','2026-12-20']+T3:
    s,c,a,p=tot([d]); P(f"  {d[5:]}{'（途中）' if d.endswith('23') else ''}: 売上 {s:,.0f}・粗利 {s-c:,.0f}・広告費 {a:,.0f}・利益 {p:,.0f}・倍率 {(s-c)/a:.2f}")
s,c,a,p=tot(T3); P(f"  3日合計: 粗利 {s-c:,.0f}・広告費 {a:,.0f}・利益 {p:,.0f}・倍率 {(s-c)/a:.2f}")
s2,c2,a2,p2=tot(PW); r2=(s2-c2)/a2; P(f"  先週の平日 12/15〜18: 利益/日 {p2/4:,.0f}・倍率 {r2:.2f} → 3日の広告費に同じ倍率なら利益 {a*(r2-1):,.0f}・差 {p-a*(r2-1):,.0f}")
P('② 商品ごと: 3日の広告費・粗利・利益・倍率｜先週の平日 倍率')
L=[]
for n in names:
    s,c,a,p=tot(T3,n); 
    if a==0 and s==0: continue
    x=tot(PW,n); L.append((p,n,a,s-c,(s-c)/a if a else None,(x[0]-x[1])/x[2] if x[2] else None))
for p,n,a,gp,r,rp in sorted(L): P(f"  {n}: 広告費 {a:,.0f}・粗利 {gp:,.0f}・利益 {p:+,.0f}・{'—' if r is None else f'{r:.2f}'}｜{'—' if rp is None else f'{rp:.2f}'}")
P(f"  赤字の商品の合計 {sum(x[0] for x in L if x[0]<0 and 'カタログ' not in x[1]):,.0f}／黒字 {sum(x[0] for x in L if x[0]>0):,.0f}")
# ---- 段階
P('③ 段階: 来た人 → カート → 買った（3日 ↔ 平日）')
Td={r['day']:r for r in rows('tot')}
Z=lambda ds:[sum(I(Td[d],k) for d in ds) for k in ('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')]
B1=[d for d in Td if '2026-11-16'<=d<='2026-12-11' and not wk(d)]; 
for lb,ds in (('11/16〜12/11 の平日',B1),('先週の平日 12/15〜18',PW),('12/21〜23',T3)):
    n,ca,o=Z(ds); P(f"  {lb}: {n/len(ds):,.0f}人/日・カート {ca/n:.2%}・カートのあと買った {o/ca:.1%}・来た100人の購入 {o/n*100:.2f}件")
n,ca,o=Z(T3); 
for lb,ds in (('11/16〜12/11 の平日',B1),('先週の平日',PW)):
    a_,b_,c_=Z(ds); P(f"  3日の見込み（{lb}の割合）: カート {n*b_/a_:.0f} → {ca}（この数以下 {le(ca,n*b_/a_):.1%}）・購入 {n*c_/a_:.0f} → {o}（{le(o,n*c_/a_):.1%}）")
# 3日つづきの平日の窓での順位
W=[d for d in sorted(Td) if not wk(d) and d not in DROP]; 
V=[]
for i in range(len(W)-2):
    ds=W[i:i+3]; n_,c_,o_=Z(ds); V.append((c_/n_,o_/n_,ds[0]))
V1=sorted(V); V2=sorted((v[1],v[2]) for v in V)
P(f"  平日3日の窓 {len(V)}個の中で: カートの割合は低いほうから {[x[2] for x in V1].index('2026-12-21')+1}番目・買う割合は {[x[1] for x in V2].index('2026-12-21')+1}番目（低い順 {[(x[1][5:],round(x[0]*100,2)) for x in V2[:6]]}）")
# ---- 広告ごとの買う人
ID={'52565416390612':'伸縮ガラスクリーナー','6982162094208':'ナノガラス脱毛パッド','52550574686812':'W固定スマホ車載ホルダー','52583270619412':'ワイド水切りワイパー','52585638480412':'スマートノーズEMS美顔器','52564932932612':'4-in-1マルチクリーナー','52587769765412':'クリアビューレインガードフィルム','52592440552412':'快適マジックインソール','52592748435012':'高見えレザードアポケット','52593610180412':'油膜除去＆撥水ガラスクリーナー','52593614043412':'ソーラー充電式トランクセンサーライト','52593798714612':'電動スピンスクラバー','52594099103412':'ホットビューラー','6966272711008':'カタログ全部（テスト）'}
C=collections.defaultdict(lambda:[0,0,0])
for r in rows('camp'):
    x=C[(r['day'],ID.get(r['utm_campaign'],'印なし・その他' if not r['utm_campaign'] else 'ほか'))]
    for i,k in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): x[i]+=I(r,k)
BD=[f'2026-12-{i:02d}' for i in range(7,21) if i!=14]
P('④ どの広告から来た人が買わなくなったか: 3日 ↔ その広告の 12/07〜20 の割合')
sm=lambda ds,n:[sum(C[(d,n)][i] for d in ds) for i in range(3)]
rowsx=[]
for n in list(dict.fromkeys(ID.values()))+['印なし・その他']:
    a=sm(T3,n); b=sm(BD,n)
    if not a[0] or not b[0]: rowsx.append((0,n,a,b,None,None)); continue
    ec,eo=a[0]*b[1]/b[0],a[0]*b[2]/b[0]; rowsx.append((a[2]-eo,n,a,b,ec,eo))
for df,n,a,b,ec,eo in sorted(rowsx,key=lambda x:x[0]):
    P(f"  {n}: 来た {a[0]}・カート {a[1]}"+(f"（見込み {ec:.1f}・この数以下 {le(a[1],ec):.0%}）・買った {a[2]}（{eo:.1f}・{le(a[2],eo):.0%}）・差 {df:+.1f}件" if ec else f"・買った {a[2]}（比べる前が無い）"))
OLD=['伸縮ガラスクリーナー','W固定スマホ車載ホルダー','ワイド水切りワイパー','カタログ全部（テスト）','クリアビューレインガードフィルム','高見えレザードアポケット','快適マジックインソール']
for lb,gs in (('車まわり＋カタログ＋インソールの7本',OLD),('美容の2本',['ナノガラス脱毛パッド','スマートノーズEMS美顔器']),('4-in-1・油膜・ソーラー',['4-in-1マルチクリーナー','油膜除去＆撥水ガラスクリーナー','ソーラー充電式トランクセンサーライト'])):
    q=[x for x in rowsx if x[1] in gs and x[4]]; k=[sum(x[2][i] for x in q) for i in range(3)]; e=[sum(x[4] for x in q),sum(x[5] for x in q)]
    P(f"  → {lb}: 来た {k[0]}・カート {k[1]}（{e[0]:.1f}・{le(k[1],e[0]):.1%}）・買った {k[2]}（{e[1]:.1f}・{le(k[2],e[1]):.1%}）")
open('deep3_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
