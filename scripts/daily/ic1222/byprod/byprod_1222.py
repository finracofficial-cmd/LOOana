# -*- coding: utf-8 -*-
# 12/22 19時台 ユーザー「購入率悪い。商品毎に詳細に分析して原因を特定して。note も参考に meta の cpm」
import json, os, math, collections
D=os.path.dirname(os.path.abspath(__file__))+'/'
o=json.load(open(D+'shop_pages_1125_1222_raw.json',encoding='utf-8'))
N={'washable-reusable-fuzz-remover':'ナノガラス脱毛パッド','nano-fine-fiber-defogging-and-windproof-window-cleaning-brush':'伸縮ガラスクリーナー','vacuum-adsorption-car-mobile-phone-folding-360-rotating-suction-cup-bracket':'W固定スマホ車載ホルダー','high-end-nose-massager-white':'スマートノーズEMS美顔器','portable-small-wireless-mini-dust-blower':'4-in-1マルチクリーナー','soft-silicone-car-squeegee-integrated-windshield-glass-scraper-tool-scratch-free-paint-safe-auto-washing-accessory-for-home-use':'ワイド水切りワイパー','soft-super-sports-shock-absorption-sweat-absorbent-sockliner-with-massage-function':'快適マジックインソール','waterproof-film-for-car-rearview-mirror':'クリアビューレインガードフィルム','solar-powered-auto-sensor-trunk-light-high-brightness-led-cargo-lamp-universal-car-rear-modification-lighting':'ソーラー充電式トランクセンサーライト','vehicle-mounted-storage-of-car-door-storage-box':'高見えレザードアポケット','anti-freeze-glass-oil-film-strong-and-effective':'油膜除去＆撥水ガラスクリーナー','long-handle-telescopic-multi-functional-electric-household-cleaning-brush':'電動スピンスクラバー','car-day-and-night-sun-goggles':'2WAY防眩サンバイザー（停止）','car-phone-holder-in-car-dashboard':'360°マルチクリップ車載スマホホルダー（停止）'}
def per(d):
    if '2026-11-25'<=d<='2026-12-13': return 'A'
    if '2026-12-15'<=d<='2026-12-20': return 'B1'
    if d>='2026-12-21': return 'B2'
K=['sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout']
P=collections.defaultdict(lambda: collections.defaultdict(lambda:[0]*4))
for r in o['a']+o['b']:
    w=per(r['day'])
    if not w: continue
    n=N.get(r['landing_page_path'].replace('/products/',''),'そのほかのページ')
    v=[int(r[k]) for k in K]
    for ww in ([w]+(['B'] if w!='A' else [])):
        for nn in (n,'全部'):
            x=P[nn][ww]
            for i in range(4): x[i]+=v[i]
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(int(k)+1)) if m>0 else 1
def z(a,na,b,nb):
    p=(a+b)/(na+nb); s=math.sqrt(p*(1-p)*(1/na+1/nb)) if 0<p<1 else 1
    return (b/nb-a/na)/s
out=[]; p_=out.append
p_('着いたページごと。A＝11/25〜12/13（ふだん）・B＝12/15〜12/22 19時ごろ（12/14 の Meta の障害の日は除く）。購入＝その来訪が決済まで終えた数')
p_('■ ① 商品ごとの購入率と、どの段で落ちたか（来訪｜カートに入れる割合｜カートのあと買う割合｜来た100人の購入 A→B・z｜A の割合なら B は何件 → 実際）')
T=P['全部']; 
def line(n):
    a,b=P[n]['A'],P[n]['B']; s=f'  {n}: '
    if a[0]<150 or b[0]<60: return s+f"B {b[0]}人・カート {b[1]/b[0]*100:.1f}%・カートのあと {b[3]/max(b[1],1)*100:.0f}%・{b[3]/b[0]*100:.2f}件（{b[3]}件）｜A は少ない（{a[0]}人）"
    e=b[0]*a[3]/a[0]
    return s+f"{a[0]:,}→{b[0]:,}人｜カート {a[1]/a[0]*100:.2f}→{b[1]/b[0]*100:.2f}%（z {z(a[1],a[0],b[1],b[0]):+.1f}）｜カートのあと {a[3]/a[1]*100:.0f}→{b[3]/max(1,b[1])*100:.0f}%（z {z(a[3],a[1],b[3],b[1]):+.1f}）｜{a[3]/a[0]*100:.2f}→{b[3]/b[0]*100:.2f}件（z {z(a[3],a[0],b[3],b[0]):+.1f}）｜見込み {e:.1f}→{b[3]}件"
order=sorted([n for n in P if n!='全部'],key=lambda n:-P[n]['B'][0])
for n in ['全部']+order: p_(line(n))
# 全体の低下を「行き先の顔ぶれ」と「同じページの中」に分ける
a,b=P['全部']['A'],P['全部']['B']; ra,rb=a[3]/a[0],b[3]/b[0]
mix=sum((P[n]['B'][0]/b[0])*(P[n]['A'][3]/P[n]['A'][0] if P[n]['A'][0]>=150 else (P[n]['B'][3]/P[n]['B'][0])) for n in order if P[n]['B'][0])
p_(f'■ ② 全体 {ra*100:.2f} → {rb*100:.2f}件/100人（差 {(rb-ra)*100:+.2f}）＝ 行き先の商品が変わった分 {(mix-ra)*100:+.2f} ＋ 同じページの中の分 {(rb-mix)*100:+.2f}（新しい商品は B の割合で置いた）')
p_('  同じページの中の足りない件数（見込み−実際）の大きい順:')
gap=[(P[n]['B'][0]*P[n]['A'][3]/P[n]['A'][0]-P[n]['B'][3],n) for n in order if P[n]['A'][0]>=150 and P[n]['B'][0]]
for g,n in sorted(gap,reverse=True): p_(f"    {n}: {g:+.1f}件")
p_('■ ③ 直近2日（12/21〜22 19時ごろ）: 商品ごとの購入（A の割合からの見込み → 実際・この数以下の確率）')
for n in ['全部']+order:
    a,b=P[n]['A'],P[n]['B2']
    if a[0]>=150 and b[0]>=20:
        e=b[0]*a[3]/a[0]; ec=b[0]*a[1]/a[0]; p_(f"  {n}: {b[0]}人・カート {ec:.1f}→{b[1]}（{le(b[1],ec):.0%}）・購入 {e:.1f}→{b[3]}（{le(b[3],e):.0%}）")
    elif b[0]>=20: p_(f"  {n}: {b[0]}人・カート {b[1]}・購入 {b[3]}（ふだんの数字が少ない）")
# ---- Meta: 同じ年代×性別にそろえた CPM・押す割合・買う割合 ----
def rd(f):
    t=json.load(open(D+f,encoding='utf-8'))['data']['data'].splitlines(); h=t[0][t[0].index('{')+1:t[0].index('}')].split(','); r=[]
    for l in t[1:]:
        v=l.strip().split(','); r.append({k:(x.strip('"') if x!='null' else '0') for k,x in zip(h,v)})
    return r
GR={'快適マジックインソール v3':'快適マジックインソール','快適マジックインソール v4':'快適マジックインソール'}
def ag(f):
    G=collections.defaultdict(lambda: collections.defaultdict(lambda:[0.0]*6))
    for r in rd(f):
        if r['gender'] not in ('male','female') or r['age']=='Unknown': continue
        c=GR.get(r['adcampaign_name'],r['adcampaign_name']); k=(r['age'],r['gender'])
        v=[float(r[x]) for x in ('cost','impressions','link_clicks','action_video_view','offsite_conversions_fb_pixel_add_to_cart','offsite_conversions_fb_pixel_purchase')]
        for cc in (c,'全部'):
            for i in range(6): G[cc][k][i]+=v[i]
    return G
A,B=ag('meta_ag_1125_1214_raw.json'),ag('meta_ag_1215_1222_raw.json')
tot=lambda g:[sum(v[i] for v in g.values()) for i in range(6)]
p_('■ ④ Meta（11/25〜12/14 → 12/15〜12/22）: 届いた相手の年代×性別をそろえて比べる')
p_('  商品｜見せる値段（相手が変わった分 × 同じ相手の中）｜クリックあたりの購入 Meta 計上（相手が変わった分 × 同じ相手の中）｜45歳以上の表示の割合')
for c in sorted(B,key=lambda c:-tot(B[c])[0]):
    if c not in A or tot(A[c])[0]<20000 or tot(B[c])[0]<15000: continue
    a,b=tot(A[c]),tot(B[c]); f=lambda g,k,i,j,d: g[k][i]/g[k][j] if g[k][j]>0 else d
    m=sum(B[c][k][1]*f(A[c],k,0,1,a[0]/a[1]) for k in B[c]); q=sum(B[c][k][2]*f(A[c],k,5,2,a[5]/a[2]) for k in B[c])
    old=lambda g:sum(v[1] for k,v in g.items() if k[0] in('45-54','55-64','65+'))/tot(g)[1]
    p_(f"  {c}: {a[0]/a[1]*1000:,.0f}→{b[0]/b[1]*1000:,.0f}円（×{(m/b[1])/(a[0]/a[1]):.2f} × ×{b[0]/m:.2f}）｜{a[5]/a[2]*100:.2f}→{b[5]/b[2]*100:.2f}%（×{(q/b[2])/(a[5]/a[2]):.2f} × ×{b[5]/q if q else 0:.2f}・見込み {q:.0f}→{b[5]:.0f}件）｜{old(A[c]):.0%}→{old(B[c]):.0%}")
# 同じ相手にほかの広告を出したときの値段との比と、Meta の評価
R={}
for f,w in (('meta_rank_1118_1124_raw.json','前'),('meta_rank_1216_1222_raw.json','後')):
    for r in rd(f):
        if float(r['cost'])<3000: continue
        R.setdefault((r['adcampaign_name'],r['adset_name'],r['ad_name']),{})[w]=(r['quality_score_organic_text'],r['quality_score_ectr_text'],r['quality_score_ecvr_text'],float(r['cost']))
J={'Average':'ふつう','Above average':'ふつうより上','Below average (bottom 35%)':'下から35%以内','Below average (bottom 20%)':'下から20%以内','Below average (bottom 10%)':'下から10%以内','No rating':'評価なし'}
p_('■ ⑤ note の見方: 見せる値段 ＝ 相手（だれに出すか）× 同じ相手の中での値付け。12/15〜12/22・同じ年代×性別に出した「ほかの自社広告」との比と、Meta の3つの評価（品質／押される見込み／買われる見込み・12/16〜22・いちばん使った広告）')
rows=[]
for c in B:
    b=tot(B[c])
    if c=='全部' or b[0]<6500: continue
    al=B['全部']; e=sum(B[c][k][1]*((al[k][0]-B[c][k][0])/(al[k][1]-B[c][k][1]) if al[k][1]-B[c][k][1]>0 else 0) for k in B[c]); allr=tot(al)
    ec=sum(B[c][k][1]*((al[k][2]-B[c][k][2])/(al[k][1]-B[c][k][1]) if al[k][1]-B[c][k][1]>0 else 0) for k in B[c])
    best=max(((v['後'][3],k,v) for k,v in R.items() if GR.get(k[0],k[0])==c and '後' in v),default=None)
    q=J[best[2]['後'][0]] if best else '—'; q0=J[best[2]['前'][0]] if best and '前' in best[2] else '（前は無い）'; e1=J[best[2]['後'][1]] if best else '—'; e2=J[best[2]['後'][2]] if best else '—'
    rows.append((b[0]/e,f"  {c}: {b[0]/b[1]*1000:,.0f}円 ＝ 相手の分 {e/b[1]*1000:,.0f}円 × 同じ相手の中 ×{b[0]/e:.2f}｜押される割合 同じ相手の ×{b[2]/ec:.2f}｜1人 {b[0]/b[2]:.0f}円｜品質 {q}（11/18〜24 {q0}）・押される {e1}・買われる {e2}"))
for _,s in sorted(rows,reverse=True): p_(s)
ch=[(k,v) for k,v in R.items() if '前' in v and '後' in v and v['前'][0]!=v['後'][0]]
p_('  品質の評価が 11/18〜24 → 12/16〜22 で変わった広告: '+('・'.join(f"{k[1]} {k[2]}（{J[v['前'][0]]}→{J[v['後'][0]]}）" for k,v in ch) or 'なし')+f"／両方にある広告 {sum(1 for v in R.values() if '前' in v and '後' in v)}本")
open(D+'byprod_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
