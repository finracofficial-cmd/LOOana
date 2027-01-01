# -*- coding: utf-8 -*-
"""1/2 朝: 1/1（金・元日）の振り返りと予算の一覧（新しい線: 上げる＝7日25%以上かつ4日20%以上）。
利益＝値引後売上−原価−その商品の広告費（決済手数料の前）。カタログ全部（テスト）の広告費は商品に配らない。"""
import json,re,collections,math
B='scripts/daily/o0101/'
s=open('scripts/product_tabs.py',encoding='utf-8').read(); ns={}; exec(s[s.index('COST = {'):s.index('PRICE = {')],ns); COST=ns['COST']
COST.update({'ナノガラス脱毛パッド':749,'車用ヒートシートクッション':1614,'静電気ペット毛取りグローブ':582})
def cost(t,v):
    if t=='ナノガラス脱毛パッド': return 757 if v in ('ピュアホワイト','セージグリーン') else 740
    if t=='クリア仕上げガラスクロス': return 757 if '30x30' in v else (717 if 'ブラック' in v else 836)
    if t=='すき間収納シートポケット': return 956 if v.startswith('レッド') else 760
    if t=='防風あったか裏起毛パンツ': return {'S':1140,'M':1148,'L':1220,'XL':1233,'XXL':1251}[v.split(' / ')[1]]
    return COST[t]
short=lambda t: re.sub(r'【[^】]*】','',t or '').replace('LOOTY','').strip()
S=json.load(open(B+'shop_1226_0101_raw.json',encoding='utf-8'))['data']
DS=[f'2026-12-{d}' for d in range(26,32)]+['2027-01-01']
P=collections.defaultdict(lambda:[0,0,0,0])   # 注文,個,売上,粗利
tot=collections.defaultdict(lambda:[0,0])
for r in S['w']['tableData']['rows']:
    t=short(r['product_title'])
    if not t or t.startswith('VIP'): continue
    gs,dc,q=float(r['gross_sales']),float(r['discounts']),float(r['net_items_sold'])
    c=0 if t=='優先配送' else cost(t,r['product_variant_title'])
    X=P[r['day'],t]; X[0]+=int(r['orders']); X[1]+=q; X[2]+=gs+dc; X[3]+=gs+dc-c*q
    tot[r['day']][0]+=gs+dc; tot[r['day']][1]+=gs+dc-c*q
for r in S['st']['tableData']['rows']:
    assert abs(tot[r['day']][0]-(float(r['gross_sales'])+float(r['discounts'])))<1,(r,tot[r['day']])
M=json.load(open(B+'meta_camp_1226_0101_raw.json',encoding='utf-8'))['data']['data'].splitlines()[1:]
AD=collections.defaultdict(float); CL=collections.defaultdict(float); ADT=collections.defaultdict(float)
def prod(c):
    c=re.sub(r'\s*v\d+.*$','',c,flags=re.I); return c.replace('ナノガラス脱毛パッド２','ナノガラス脱毛パッド')
for l in M:
    d,c,co,cl,im=[x.strip() for x in l.split(',')]
    ADT[d]+=float(co)
    AD[d,prod(c)]+=float(co); CL[d,prod(c)]+=float(cl) if cl!='null' else 0
W={'昨日':DS[6:],'2日':DS[5:],'4日':DS[3:],'7日':DS}
out=[]; p=lambda *a:(out.append(' '.join(map(str,a))),print(*a))
p('■ 店全体（日ごと）'); 
for d in DS:
    sale,gp=tot[d]; a=ADT[d]; p(d[5:],'売上',round(sale),'粗利',round(gp),'広告費',round(a),'利益',round(gp-a),'率',f'{(gp-a)/sale:.0%}','倍率',f'{gp/a:.2f}')
for k,ds in W.items():
    sale=sum(tot[d][0] for d in ds); gp=sum(tot[d][1] for d in ds); a=sum(ADT[d] for d in ds)
    p(k,'利益/日',round((gp-a)/len(ds)),'率',f'{(gp-a)/sale:.0%}','倍率',f'{gp/a:.2f}')
prods=sorted({t for (d,t) in AD if AD[d,t]>0 and t!='カタログ全部（テスト）'}|{t for (d,t) in P},key=lambda t:-sum(P[d,t][2] for d in DS))
p('\n■ 商品ごと（利益率＝利益÷売上｜注文｜広告費）  昨日｜2日｜4日｜7日')
rows=[]
for t in prods:
    cells=[]
    for k,ds in W.items():
        sale=sum(P[d,t][2] for d in ds); gp=sum(P[d,t][3] for d in ds); a=sum(AD[d,t] for d in ds); o=sum(P[d,t][0] for d in ds)
        pr=gp-a; cells.append((pr/sale if sale else (None if a==0 else -9),round(pr),o,round(a)))
    a7=cells[3][3]
    if a7<3000 and cells[3][1]<5000: continue
    f=lambda x: '—' if x[0] is None else ('赤(売上0)' if x[0]==-9 else f'{x[0]:.0%}')
    p(f'{t[:22]:<22}', ' ｜ '.join(f'{f(x)} {x[1]:+} ({x[2]}件/{x[3]})' for x in cells))
    rows.append((t,cells))
p('\n■ 予算の判定（7日25%以上かつ4日20%以上→+2割／7日0〜20%かつ直近2日とも赤字→−2割／7日赤字か4日−30%以下→止める）')
for t,c in rows:
    r7,r4=c[3][0],c[2][0]; d1=c[0][1]; d0=c[1][1]-c[0][1]
    if c[3][3]==0: j='広告なし'
    elif r7 is None or r7==-9 or r7<0 or (r4 is not None and r4!=-9 and r4<=-0.30): j='止める側'
    elif r7>=0.25 and r4 is not None and r4>=0.20: j='上げる'
    elif r7<0.20 and d1<0 and d0<0: j='下げる'
    else: j='そのまま'
    p(f'{t[:22]:<22}', j, f'7日{c[3][0] if c[3][0] in (None,-9) else round(c[3][0]*100)}% 4日{c[2][0] if c[2][0] in (None,-9) else round(c[2][0]*100)}% 12/31 {d0:+} 1/1 {d1:+}')
# カタログ
p('\n■ カタログ全部（テスト）広告費 昨日',round(AD[DS[6],'カタログ全部（テスト）']),' 7日',round(sum(AD[d,'カタログ全部（テスト）'] for d in DS)))
Z={r['day']:r for r in S['se']['tableData']['rows']}
p('\n■ 来訪→カート→購入（日ごと）')
for d in sorted(Z):
    r=Z[d]; s_,c,o=int(r['sessions']),int(r['sessions_with_cart_additions']),int(r['sessions_that_completed_checkout'])
    p(d[5:],s_,f'カート{c/s_:.1%}',f'購入{o/s_:.2%}')
p('\n■ 広告（日ごと・カタログ込み）')
IM=collections.defaultdict(float)
CLT=collections.defaultdict(float)
for l in M:
    d,c,co,cl,im=[x.strip() for x in l.split(',')]
    IM[d]+=float(im) if im!='null' else 0; CLT[d]+=float(cl) if cl!='null' else 0
OD={r['day']:int(r['orders']) for r in S['st']['tableData']['rows']}
for d in DS: p(d[5:],'注文',OD[d],'CPM',round(ADT[d]/IM[d]*1000),'押す',f'{CLT[d]/IM[d]:.2%}','1人',round(ADT[d]/CLT[d]),'1件の広告費',round(ADT[d]/OD[d]),'1件の粗利',round(tot[d][1]/OD[d]))
p('\n■ 見込み（1/1の広告費÷その商品の12/25〜31のCPA）と実際')
K=json.load(open('scripts/daily/o1231/review_cpa_1225_1231.json',encoding='utf-8'))
es=rs=0
for t,(o,a) in sorted(K.items(),key=lambda x:-x[1][1]):
    ad=AD['2027-01-01',t]
    if ad<=0 or o==0: continue
    e=ad/(a/o); r_=P['2027-01-01',t][0]; es+=e; rs+=r_
    lo=sum(math.exp(-e)*e**i/math.factorial(i) for i in range(r_+1)); hi=1-sum(math.exp(-e)*e**i/math.factorial(i) for i in range(r_))
    p(f'{t[:20]:<20}',f'CPA{a/o:.0f} 見込み{e:.1f} 実際{r_} 以下{lo:.0%} 以上{hi:.0%}')
p('合計 見込み',round(es,1),'実際',rs)
p('\n■ カタログ全部（テスト）印つき（1/1・4日・7日）')
for k,ds in W.items():
    g=sum(float(r['gross_sales'])+float(r['discounts'])-(0 if short(r['product_title']).startswith('VIP') else COST[short(r['product_title'])]*float(r['net_items_sold'])) for r in S['u7']['tableData']['rows'] if r['product_title'] and r['day'] in ds)
    a=sum(AD[d,'カタログ全部（テスト）'] for d in ds); p(k,'粗利',round(g),'広告費',round(a),'倍率',f'{g/a:.2f}','利益',round(g-a))
open(B+'review_0102.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
