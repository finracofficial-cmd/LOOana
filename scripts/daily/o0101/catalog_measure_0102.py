# -*- coding: utf-8 -*-
"""1/2 01時台 ユーザー「カタログは倍率？ROAS？どっち？カタログの効果ってちゃんと測れてるの？」
カタログ全部（テスト）を7日ずつ: Shopify の印つき注文（最後に来た入口がカタログ）と Meta 計上（7日クリック・1日見ただけ 等）を並べる"""
import json,datetime,collections,sys
B='scripts/daily/o0101/'
src=open(B+'review_0102.py',encoding='utf-8').read(); ns={'print':lambda *a,**k:None}
exec(src.split("out=[]; p=")[0],ns); short,COST=ns['short'],dict(ns['COST'])
g={}; s0=open('scripts/product_tabs.py',encoding='utf-8').read(); exec(s0[s0.index('COST = {'):s0.index('PRICE = {')],g)
for k,v in g['COST'].items(): COST.setdefault(k,v)
S=json.load(open(B+'catalog_60d_shop_raw.json'))['data']; M=json.load(open(B+'catalog_60d_meta_raw.json'))['data']['data']
out=[]
def p(*a): out.append(' '.join(map(str,a))); print(out[-1])
D0=datetime.date(2026,11,3); wk=lambda d:(datetime.date.fromisoformat(d)-datetime.date(2026,11,7)).days//7   # 12/26〜1/1 が最後の週
R=collections.defaultdict(lambda:[0.0]*6); miss=collections.Counter()
for l in M.splitlines()[1:]:
    d,c,i,k,n,v=[x.strip() for x in l.split(',')]; z=lambda x:0.0 if x=='null' else float(x); w=R[wk(d)]; w[0]+=z(c); w[4]+=z(n); w[5]+=z(v)
for r in S['d']['tableData']['rows']: R[wk(r['day'])][1]+=int(r['orders'])
bad=0
for r in S['c']['tableData']['rows']:
    t=short(r['product_title']) if r['product_title'] else ''
    if not t or t.startswith('VIP'): continue
    s=float(r['gross_sales'])+float(r['discounts']); q=float(r['net_items_sold'])
    if t not in COST and t!='優先配送': miss[t]+=s; continue
    w=R[wk(r['day'])]; w[2]+=s; w[3]+=s-(0 if t=='優先配送' else COST[t])*q
p('原価が無く除いた商品',dict(miss))
p('週の始まり｜広告費/日｜Shopify 注文｜売上｜ROAS｜倍率｜利益/日｜Meta 購入｜Meta ROAS｜Meta÷Shopify 注文')
def line(nm,w,n): p(f"{nm}｜{w[0]/n:,.0f}｜{w[1]:.0f}｜{w[2]:,.0f}｜{w[2]/w[0]:.2f}｜{w[3]/w[0]:.2f}｜{(w[3]-w[0])/n:+,.0f}｜{w[4]:.0f}｜{w[5]/w[0]:.2f}｜{w[4]/w[1]:.2f}")
for k in sorted(R):
    if k<0: continue
    line(str(datetime.date(2026,11,7)+datetime.timedelta(7*k)),R[k],7)
K=[k for k in R if k>=0]; su=lambda ks:[sum(R[k][j] for k in ks) for j in range(6)]
line('11/07〜1/1 56日',su(K),7*len(K)); m=max(K); line('直近28日',su([m,m-1,m-2,m-3]),28); line('その前28日',su([m-4,m-5,m-6,m-7]),28)
w=su(K); p('粗利率',round(w[3]/w[2],3),'→ 倍率1.0=ROAS',round(w[2]/w[3],2),'1.25=',round(1.25*w[2]/w[3],2),'1.5=',round(1.5*w[2]/w[3],2))
# 印の無い注文（週）: カタログの額が増えたとき増えたか
U=collections.Counter()
for r in S['n']['tableData']['rows']: U[wk(r['day'])]+=int(r['orders'])
p('印なしの注文/週',[U[k] for k in sorted(K)])
open(B+'catalog_measure_0102.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
