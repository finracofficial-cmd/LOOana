# -*- coding: utf-8 -*-
"""12/23 21:24 ユーザー「cvrとかのパフォーマンスは？」: CPM・CTR・1人呼ぶ値段・カート率・カート→購入・CVR・1件売る広告費を、午前／12〜20時台／1日で、12月の平日15日の同じ時間と比べる。着いたページごとも。途中の数字。"""
import json,csv,re,math,datetime,collections,glob,os
R='/home/user/LOOana/'; H=R+'scripts/daily/ic1223/h19b/'; T='2026-12-23'; out=[]; P=out.append
f='shop_2124_raw.json'
if not os.path.exists(f):
    src=sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'),key=os.path.getmtime)[-1]; best=[None]
    def walk(x):
        if isinstance(x,str):
            if x.startswith('{"data":{"h"') and '"l":{' in x and '"b":{' in x and '"sessions":"125"' in x: best[0]=x
        elif isinstance(x,dict): [walk(v) for v in x.values()]
        elif isinstance(x,list): [walk(v) for v in x]
    for l in open(src):
        if 'washable-reusable-fuzz-remover' in l and '125' in l: walk(json.loads(l))
    open(f,'w').write(best[0])
d=json.load(open(f))['data']; rows=lambda k:d[k]['tableData']['rows']
K=('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')
S={(r['date'],int(r['hour'])):[int(r[k]) for k in ('visits','cart','checkout','buy')] for r in csv.DictReader(open(R+'data/daily/daily_sessions_hour.csv'))}
for r in rows('h'): S[(T,int(r['hour_of_day']))]=[int(r[k]) for k in K]
O={(r['day'],int(r['hour_of_day'])):int(r['orders']) for r in json.load(open(H+'shop_oh_1201_1223_raw.json'))['data']['oh']['tableData']['rows'] if r['day'] and r['day']!=T}
for r in rows('o'): O[(T,int(r['hour_of_day']))]=int(r['orders'])
M=collections.defaultdict(lambda:[0.,0.,0.])
for l in json.load(open(H+'meta_hour_1201_1223_raw.json'))['data']['data'].split('\n')[1:]:
    m=re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):[^"]*",(\S+)',l)
    if m and m[1]!=T: M[(m[1],int(m[2]))]=[0 if x=='null' else float(x) for x in m[3].split(',')][:3]
for l in json.load(open('meta_camphour_2120_raw.json'))['data']['data'].split('\n')[1:]:
    m=re.match(r'\s*2026-12-23,(.+),"(\d\d):[^"]*",([^,]+),([^,]+),([^,]+)$',l)
    for i,x in enumerate(m.groups()[2:]): M[(T,int(m[2]))][i]+=0 if x=='null' else float(x)
WD=[f'2026-12-{x:02d}' for x in range(1,23) if x!=14 and datetime.date(2026,12,x).weekday()<5]
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1)) if k>=0 else 0
def agg(ds,hr):
    v=[sum(S.get((x,h),[0]*4)[i] for x in ds for h in hr) for i in range(4)]; m=[sum(M[(x,h)][i] for x in ds for h in hr) for i in range(3)]
    return v,m,sum(O.get((x,h),0) for x in ds for h in hr)
P(f'① 今日（平日{len(WD)}日の同じ時間）')
for lb,hr in (('0〜11時台',range(12)),('12〜20時台',range(12,21)),('0〜20時台',range(21))):
    v,m,o=agg([T],hr); V,MM,OO=agg(WD,hr); n=len(WD)
    P(f'  {lb}: CPM {1000*m[0]/m[1]:,.0f}円（{1000*MM[0]/MM[1]:,.0f}）｜CTR {m[2]/m[1]:.2%}（{MM[2]/MM[1]:.2%}）｜1人呼ぶ値段 {m[0]/m[2]:.0f}円（{MM[0]/MM[2]:.0f}）')
    lo=lambda k,e: f'この数以下 {le(k,e):.0%}' if k<e else f'この数以上 {1-le(k-1,e):.0%}'
    P(f'     来た人 {v[0]}（{V[0]/n:.0f}）｜カート {v[1]}＝{v[1]/v[0]:.1%}（{V[1]/V[0]:.1%}・見込み {v[0]*V[1]/V[0]:.1f}・{lo(v[1],v[0]*V[1]/V[0])}）｜カートのあと買った {v[3]}/{v[1]}＝{v[3]/v[1]:.0%}（{V[3]/V[1]:.0%}）｜CVR {v[3]/v[0]:.2%}（{V[3]/V[0]:.2%}・見込み {v[0]*V[3]/V[0]:.1f}・{lo(v[3],v[0]*V[3]/V[0])}）｜注文 {o}（{OO/n:.1f}）｜1件売る広告費 {m[0]/o:,.0f}円（{MM[0]/OO:,.0f}）')
    day=sorted((agg([x],hr)[0][3]/agg([x],hr)[0][0],x[5:]) for x in WD); P(f'     CVR が今日より低い平日 {sum(a<v[3]/v[0] for a,_ in day)}/{n}（{day[0][0]:.2%}〜{day[-1][0]:.2%}）')
P('② 12時からの時間ごと: 時｜来た人｜カート｜買った')
for h in range(12,22): x=S[(T,h)]; P(f'  {h}時台｜{x[0]}｜{x[1]}（{x[1]/x[0]:.1%}）｜{x[3]}（{x[3]/x[0]:.1%}）')
x=[sum(S[(T,h)][i] for h in range(20,22)) for i in range(4)]; P(f'  20時〜21:24 まとめ {x[0]}人・カート {x[1]/x[0]:.1%}・CVR {x[3]/x[0]:.2%}（ふだんの夜 20〜23時台 2.95%・12/17〜22 の夜 1.93%）')
NM={'washable-reusable':'ナノガラス脱毛パッド','vacuum-adsorption':'W固定スマホ車載ホルダー','thickened-magic':'クリア仕上げガラスクロス','high-end-nose':'スマートノーズEMS美顔器','anti-freeze-glass':'油膜除去＆撥水ガラスクリーナー','nano-fine-fiber':'伸縮ガラスクリーナー','portable-small-wireless':'4-in-1マルチクリーナー','soft-super-sports':'快適マジックインソール','soft-silicone-car':'ワイド水切りワイパー','solar-powered':'ソーラー充電式トランクセンサーライト','vehicle-mounted':'高見えレザードアポケット','waterproof-film':'クリアビューレインガードフィルム'}
nm=lambda p: next((b for a,b in NM.items() if '/'+a in p),None); B={nm(r['landing_page_path']):r for r in rows('b') if nm(r['landing_page_path'])}
P('③ 着いたページ（12時から・12/09〜12/22 の14日の割合からの見込み）: ページ｜来た人｜カート（見込み）｜買った（見込み）｜CVR｜14日のCVR')
g=lambda r:[int(r[k]) for k in (K[0],K[1],K[3])]; tot=[0,0.,0,0.]
for r in rows('l'):
    z=nm(r['landing_page_path'])
    if not z: continue
    a,c,b=g(r); A,C,Bb=g(B[z]); tot=[tot[0]+c,tot[1]+a*C/A,tot[2]+b,tot[3]+a*Bb/A]
    P(f'  {z}｜{a}｜{c}（{a*C/A:.1f}）｜{b}（{a*Bb/A:.1f}）｜{b/a:.1%}｜{Bb/A:.2%}')
P(f'  合計 カート {tot[0]}（{tot[1]:.1f}）・買った {tot[2]}（{tot[3]:.1f}）')
open('cvr_2124.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
