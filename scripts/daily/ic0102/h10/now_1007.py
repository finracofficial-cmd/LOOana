# -*- coding: utf-8 -*-
"""1/2 10:07 ユーザー「今時点の分析して。悪い？cvr低いの年始だから？安くて薄い人が来てるから？」（1/2 は途中）"""
import json,re,math,os
B=os.path.dirname(os.path.abspath(__file__))+'/'
out=[]; p=lambda s='':out.append(s)
pois=lambda k,l:sum(math.exp(-l)*l**i/math.factorial(i) for i in range(k+1))
S1=json.load(open(B+'shop1_raw.json'))['data']; S2=json.load(open(B+'shop2_raw.json'))['data']
R=lambda S,k:S[k]['tableData']['rows']
H={}
for d,h,c,i,l in re.findall(r'(\d{4}-\d\d-\d\d),\\*"(\d\d):00:00 - \d\d:59:59\\*",([\d.]+),(\d+),(\d+|null)',open(B+'meta_hour_raw.json').read()):
    H[d,int(h)]=(float(c),int(i),0 if l=='null' else int(l))
D=sorted({d for d,_ in H})
M=lambda d,hi:[sum(H.get((d,h),(0,0,0))[j] for h in range(hi)) for j in range(3)]
ses={r['day']:r for r in R(S1,'s')}; od={r['day']:r for r in R(S1,'d')}
p('■ 0〜9時台どうし（日｜来た人｜カート率｜決済画面→購入｜買う割合｜注文｜1人呼ぶ値段｜見せる値段｜押す割合｜1件の広告費｜売上÷広告費）')
for d in D:
    r=ses[d]; s,c,k,b=[int(r[x]) for x in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')]
    o=int(od[d]['orders']); n=float(od[d]['gross_sales'])+float(od[d]['discounts']); a,i,l=M(d,10)
    p(f'{d[5:]} {s:4d} {c/s:.2%} {b/k:.0%} {b/s:.2%} {o:3d} {a/l:4.0f} {a/i*1000:5.0f} {l/i:.2%} {a/o:5.0f} {n/a:.2f}')
def grp(a,b):
    ds=[d for d in ses if a<=d<=b]; return [sum(int(ses[d][x]) for d in ds) for x in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')]
t=grp('2027-01-02','2027-01-02')
for nm,a,b in (('12/01〜25','2026-12-01','2026-12-25'),('12/26〜1/1','2026-12-26','2027-01-01')):
    g=grp(a,b); ec=t[0]*g[1]/g[0]; eb=t[0]*g[3]/g[0]
    p(f'0〜9時台 {nm}: カート {g[1]/g[0]:.2%} 完了 {g[3]/g[2]:.0%} 買う {g[3]/g[0]:.2%} → 今日の見込み カート {ec:.1f}（実際{t[1]}・この数以下{pois(t[1],ec):.0%}） 購入 {eb:.1f}（実際{t[3]}・{pois(t[3],eb):.0%}）')
p('\n■ 広告から来た人／それ以外（終日・1/2は途中）')
m={r['day']:r for r in R(S2,'m')}; n={r['day']:r for r in R(S2,'n')}
def agg(T,ds):
    s=sum(int(T[d]['sessions']) for d in ds); return s,sum(int(T[d]['sessions_with_cart_additions']) for d in ds),sum(int(T[d]['sessions_that_completed_checkout']) for d in ds),sum(int(T[d]['sessions'])*float(T[d]['bounce_rate']) for d in ds)
for nm,a,b in (('12/01〜25','2026-12-01','2026-12-25'),('12/26〜31','2026-12-26','2026-12-31'),('1/1','2027-01-01','2027-01-01'),('1/2途中','2027-01-02','2027-01-02'),('12/26〜1/2','2026-12-26','2027-01-02')):
    ds=[d for d in n if a<=d<=b]; x=agg(m,ds); y=agg(n,ds); z=[y[i]-x[i] for i in range(4)]
    p(f'{nm}: 広告 {x[0]}人 カート{x[1]/x[0]:.2%} 買う{x[2]/x[0]:.2%}({x[2]}) すぐ帰る{x[3]/x[0]:.1%} ｜ それ以外 {z[0]}人 カート{z[1]/z[0]:.2%}({z[1]}) 買う{z[2]/z[0]:.2%}({z[2]}) すぐ帰る{z[3]/z[0]:.1%}')
import statistics as st
E=[d for d in D if d!='2027-01-02']
cp=[M(d,24)[0]/M(d,24)[2] for d in E]; cv=[int(m[d]['sessions_that_completed_checkout'])/int(m[d]['sessions']) for d in E]; ct=[int(m[d]['sessions_with_cart_additions'])/int(m[d]['sessions']) for d in E]; bo=[float(m[d]['bounce_rate']) for d in E]
p(f'12/19〜1/1の14日: 1人呼ぶ値段との相関 買う割合 {st.correlation(cp,cv):+.2f} カート {st.correlation(cp,ct):+.2f} すぐ帰る {st.correlation(cp,bo):+.2f}')
p('\n■ 商品ごと（1/2 途中）: 注文(個) 広告費 粗利 利益 1人 ｜7日のCPAで見込む件数')
T=[('W固定スマホ車載ホルダー',4,4,15920,1069,5809,109,62,109191),('クリップ式ソーラーセンサーライト',2,4,19920-2241,1550,3798,26,25,76835),('ワイド水切りワイパー',2,3,11940-796,963,3380,36,28,59866),('高見えレザードアポケットv3',1,3,11940-1791,666,3206,25,10,20747),('ソーラー充電式トランクセンサーライト',1,2,9960-996,1214,3805,55,26,100084),('クリアビューレインガードフィルム',1,2,7960-796,798,1373,8,16,39418),('4-in-1マルチクリーナー',1,1,6980,2961,2715,33,23,63710),('スマートノーズEMS美顔器v3',1,1,6980,2453,4712,52,22,39957),('ナノガラス脱毛パッド',1,1,3980,757,2546,42,37,100633),('伸縮ガラスクリーナー v3',0,0,0,0,2315,30,27,42819),('ナノコーティングスプレー',0,0,0,0,3000,38,7,13644),('油膜除去＆撥水ガラスクリーナー',0,0,0,0,4595,77,34,94757)]
so=sn=sg=sa=se=0
for nm,o,q,net,c,a,l,o7,a7 in T:
    g=net-q*c; e=a/(a7/o7); p(f'{nm} {o}({q}) 広告費{a} 粗利{g} 利益{g-a:+d} 1人{a/l:.0f}円 見込み{e:.1f} 以下{pois(o,e):.0%}'); so+=o;sn+=net;sg+=g;sa+=a;se+=e
A=sa+4058; p(f'計 注文{so} 売上{sn} 粗利{sg} 広告費（カタログ4,058込み）{A} 利益{sg-A:+d} 率{(sg-A)/sn:.0%} 倍率{sg/A:.2f} 見込み{se:.1f} この数以下{pois(so,se):.0%} 1件の広告費{A/so:.0f} ÷3,000={A/3000:.1f} 以下{pois(so,A/3000):.0%} 1注文の粗利{sg/so:.0f}')
open(B+'now_1007.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
