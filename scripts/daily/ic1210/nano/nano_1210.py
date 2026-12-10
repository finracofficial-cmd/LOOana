# -*- coding: utf-8 -*-
"""12/10 ユーザー「ガラスクリーナーは良いけどナノガラス脱毛の立て直しな」
ナノガラス脱毛パッド: ①商品ページの段（日ごと・12/09 からの時間帯）②広告セット別（今の広告A＝ナノガラス脱毛パッド２・冬テスト）の広告費・1人呼ぶ値段・utm の注文 ③届いた相手（年代×性別）と配置の移り変わり・区分ごとの1購入の広告費（Meta 計上）"""
import json, collections, math, datetime
def load(f):
    d=json.load(open(f)); s=d['data']['data']; L=s.split('\n'); hdr=L[0][L[0].index('{')+1:L[0].index('}')].split(',')
    return [dict(zip(hdr,l.strip().split(','))) for l in L[1:] if len(l.strip().split(','))==len(hdr)]
num=lambda v: 0.0 if v in ('null','',None) else float(v)
out=[]
def P(*a): out.append(' '.join(str(x) for x in a))
def pois_le(k,lam): return sum(math.exp(-lam+i*math.log(lam)-math.lgamma(i+1)) for i in range(int(k)+1))
def binom_le(k,n,p): return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))
sh=json.load(open('shop_nano_daily_utm_raw.json'))['data']
# ① 商品ページの段
P('■ ① ナノガラス脱毛パッドの商品ページから入った来訪（日ごと）: 来訪｜カート率｜決済画面→購入｜来訪あたり購入')
rows=sh['n']['tableData']['rows']; base=[r for r in rows if '2026-11-12'<=r['day']<='2026-12-08']
bs=sum(int(r['sessions']) for r in base); bc=sum(int(r['sessions_with_cart_additions']) for r in base); bk=sum(int(r['sessions_that_reached_checkout']) for r in base); bp=sum(int(r['sessions_that_completed_checkout']) for r in base)
P(f"  11/12〜12/08（27日）: 来訪 {bs:,}・カート率 {bc/bs*100:.2f}%・決済画面からの完了 {bp/bk*100:.1f}%・来訪あたり購入 {bp/bs*100:.2f}%（1日 {bp/27:.1f}件）")
for r in rows:
    if r['day']>='2026-12-04':
        s,c,k,p=(int(r[x]) for x in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout'))
        P(f"  {r['day'][5:]}: {s}｜{c/s*100:.1f}%｜{k}→{p}｜{p/s*100:.2f}%")
N=json.load(open('shop_nano_hourly_raw.json'))['data']
j=lambda z: datetime.datetime.fromisoformat(z.replace('Z','+00:00'))+datetime.timedelta(hours=9)
t=[0,0,0,0]
for r in N['nv']['tableData']['rows']:
    if j(r['hour'])>=datetime.datetime.fromisoformat('2026-12-09T09:00:00+00:00'):
        for i,x in enumerate(('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')): t[i]+=int(r[x])
P(f"  12/09 09時〜12/10 14時台: 来訪 {t[0]}・カート {t[1]}（{t[1]/t[0]*100:.1f}%・ふだんの割合なら見込み {t[0]*bc/bs:.1f}・この数以下 {pois_le(t[1],t[0]*bc/bs)*100:.1f}%）・決済画面 {t[2]}・購入 {t[3]}（見込み {t[0]*bp/bs:.1f}・この数以下 {pois_le(t[3],t[0]*bp/bs)*100:.2f}%）・決済画面からの完了 {t[3]}/{t[2]}（ふだん {bp/bk*100:.0f}% なら この数以下 {binom_le(t[3],t[2],bp/bk)*100:.2f}%）")
# 注文（商品を含む注文）の時間
oh=[(j(r['hour']),int(r['orders'])) for r in N['nh']['tableData']['rows']]
def cnt(a,b): return sum(o for t_,o in oh if datetime.datetime.fromisoformat(a+':00+00:00')<=t_<datetime.datetime.fromisoformat(b+':00+00:00'))
P(f"  注文（ナノガラス脱毛パッドを含む注文）: 12/08 {cnt('2026-12-08T00:00','2026-12-09T00:00')}件・12/09 0〜15時台 {cnt('2026-12-09T00:00','2026-12-09T16:00')}件・12/09 16時〜12/10 14時台 {cnt('2026-12-09T16:00','2026-12-10T15:00')}件（その前の14日の同じ長さ〔16時〜翌14時台〕: "+'・'.join(str(cnt(f'2026-{m:02d}-{d:02d}T16:00', (datetime.date(2026,m,d)+datetime.timedelta(days=1)).isoformat()+'T15:00')) for m,d in [(11,26),(11,27),(11,28),(11,29),(11,30),(12,1),(12,2),(12,3),(12,4),(12,5),(12,6),(12,7),(12,8)])+'）')
# ② 広告セット別
A=load('meta_nano_adset_daily_raw.json')
U=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0,0]))
for r in sh['u']['tableData']['rows']:
    k={'6982375685008':'ナノガラス脱毛パッド２','52591064841012':'ナノガラス脱毛パッド２冬テスト'}.get(r['order_utm_content'])
    if k: x=U[k][r['day']]; x[0]+=int(r['orders']); x[1]+=int(r['gross_sales'])+int(r['discounts']); x[2]+=int(r['net_items_sold'])
P('\n■ ② 広告セット別（日ごと）: 広告費｜クリック｜1人呼ぶ値段｜クリック率｜②3秒まで見た｜③見た人が押す｜Meta カート・購入｜Shopify の印つき注文・倍率（原価 750円/個で計算）')
def line(name,days):
    c=i=cl=at=pu=vv=0
    for r in A:
        if r['adset_name']==name and r['date'] in days: c+=num(r['cost']); i+=num(r['impressions']); cl+=num(r['link_clicks']); at+=num(r['offsite_conversions_fb_pixel_add_to_cart']); pu+=num(r['offsite_conversions_fb_pixel_purchase']); vv+=num(r['action_video_view'])
    o=sum(U[name][d][0] for d in days); s=sum(U[name][d][1] for d in days); q=sum(U[name][d][2] for d in days)
    if not c: return None
    n=len(days)
    return f"広告費/日 {c/n:,.0f}｜クリック/日 {cl/n:.0f}｜{c/cl:.0f}円｜{cl/i*100:.2f}%｜{vv/i*100:.1f}%｜{cl/vv*100:.1f}%｜カート {at:.0f}・購入 {pu:.0f}（購入÷クリック {pu/cl*100:.2f}%）｜印つき {o}件（1日 {o/n:.1f}）・倍率 {(s-q*750)/c:.2f}" if o or True else ''
rng=lambda a,b: [(datetime.date.fromisoformat(a)+datetime.timedelta(days=k)).isoformat() for k in range((datetime.date.fromisoformat(b)-datetime.date.fromisoformat(a)).days+1)]
for lbl,(a,b) in {'11/12〜11/20':('2026-11-12','2026-11-20'),'11/21〜11/30':('2026-11-21','2026-11-30'),'12/01〜12/05':('2026-12-01','2026-12-05'),'12/06〜12/09':('2026-12-06','2026-12-09'),'12/10（〜14時台）':('2026-12-10','2026-12-10')}.items():
    P(f"  ナノガラス脱毛パッド２（今の広告A） {lbl}: {line('ナノガラス脱毛パッド２',rng(a,b))}")
for lbl,(a,b) in {'12/06〜12/09':('2026-12-06','2026-12-09'),'12/10（〜14時台）':('2026-12-10','2026-12-10'),'通算 12/06〜12/10':('2026-12-06','2026-12-10')}.items():
    P(f"  ナノガラス脱毛パッド２冬テスト {lbl}: {line('ナノガラス脱毛パッド２冬テスト',rng(a,b))}")
P('  （印つき注文は utm_content で数えた分。印のない注文は入っていない＝倍率は低めに出る。12/01 より前は取っていない）')
# ③ 相手
G=load('meta_nano_agegender_raw.json')
def seg(r):
    a=r['age']; g={'female':'女性','male':'男性'}.get(r['gender'])
    if not g or a=='Unknown': return None
    a2={'18-24':'18〜24','25-34':'25〜34','35-44':'35〜44'}.get(a,'45以上')
    return g+a2
P('\n■ ③ 届いた相手（年代×性別）: 広告費の割合 の移り変わりと、区分ごとの 1人呼ぶ値段・購入÷クリック・1購入の広告費（Meta 計上・11/24〜12/09）')
PER={'11/24〜11/30':('2026-11-24','2026-11-30'),'12/01〜12/05':('2026-12-01','2026-12-05'),'12/06〜12/09':('2026-12-06','2026-12-09')}
for name in ('ナノガラス脱毛パッド２','ナノガラス脱毛パッド２冬テスト'):
    tot=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0,0,0]))
    for r in G:
        if r['adset_name']!=name: continue
        k=seg(r)
        if not k: continue
        for lbl,(a,b) in list(PER.items())+[('全体',('2026-11-24','2026-12-09'))]:
            if a<=r['date']<=b: x=tot[lbl][k]; x[0]+=num(r['cost']); x[1]+=num(r['link_clicks']); x[2]+=num(r['offsite_conversions_fb_pixel_purchase']); x[3]+=num(r['offsite_conversions_fb_pixel_add_to_cart'])
    if not tot['全体']: continue
    P(f'  {name}')
    for k in ['女性18〜24','女性25〜34','女性35〜44','女性45以上','男性18〜24','男性25〜34','男性35〜44','男性45以上']:
        sh_=' → '.join(f"{tot[l][k][0]/max(1,sum(v[0] for v in tot[l].values()))*100:.0f}%" for l in PER if tot[l])
        x=tot['全体'][k]
        P(f"    {k}: 割合 {sh_}｜1人 {x[0]/max(1,x[1]):.0f}円・購入÷クリック {x[2]/max(1,x[1])*100:.1f}%・1購入 {x[0]/x[2] if x[2] else float('nan'):,.0f}円（購入 {x[2]:.0f}件・広告費 {x[0]:,.0f}）")
    f=sum(v[0] for k,v in tot['全体'].items() if k.startswith('女性')); m=sum(v[0] for k,v in tot['全体'].items() if k.startswith('男性'))
    fp=sum(v[2] for k,v in tot['全体'].items() if k.startswith('女性')); mp=sum(v[2] for k,v in tot['全体'].items() if k.startswith('男性'))
    P(f"    女性 合計: 広告費 {f:,.0f}・購入 {fp:.0f}・1購入 {f/max(1,fp):,.0f}円／男性 合計: 広告費 {m:,.0f}・購入 {mp:.0f}・1購入 {m/max(1,mp):,.0f}円")
# 配置
Pl=load('meta_nano_place_raw.json')
def pk(r):
    return {('instagram','feed'):'Instagram フィード',('instagram','instagram_reels'):'Instagram リール',('instagram','instagram_stories'):'Instagram ストーリーズ'}.get((r['publisher_platform'],r['platform_position']),'その他')
P('\n■ ③-2 配置（今の広告A）: 広告費の割合の移り変わり｜1人呼ぶ値段・購入÷クリック・1購入の広告費（11/24〜12/09）')
tot=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0,0]))
for r in Pl:
    if r['adset_name']!='ナノガラス脱毛パッド２': continue
    for lbl,(a,b) in list(PER.items())+[('全体',('2026-11-24','2026-12-09'))]:
        if a<=r['date']<=b: x=tot[lbl][pk(r)]; x[0]+=num(r['cost']); x[1]+=num(r['link_clicks']); x[2]+=num(r['offsite_conversions_fb_pixel_purchase'])
for k in ['Instagram フィード','Instagram リール','Instagram ストーリーズ','その他']:
    sh_=' → '.join(f"{tot[l][k][0]/sum(v[0] for v in tot[l].values())*100:.0f}%" for l in PER)
    x=tot['全体'][k]; P(f"    {k}: 割合 {sh_}｜1人 {x[0]/max(1,x[1]):.0f}円・購入÷クリック {x[2]/max(1,x[1])*100:.1f}%・1購入 {x[0]/max(1,x[2]):,.0f}円（購入 {x[2]:.0f}件）")
open('nano_1210.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
