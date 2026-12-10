# -*- coding: utf-8 -*-
"""配信先（配置・年代×性別）の割合が変わった分と、同じ配信先の中で変わった分を分ける。直前 11/26〜12/06 ↔ 直近 12/07〜12/09。Meta の数字（購入は Meta 計上）。"""
import json, collections
def load(f):
    d=json.load(open(f)); s=d['data']['data']; L=s.split('\n'); hdr=L[0][L[0].index('{')+1:L[0].index('}')].split(',')
    out=[]
    for l in L[1:]:
        x=l.strip().split(',')
        if len(x)!=len(hdr): continue
        out.append(dict(zip(hdr,x)))
    return out
num=lambda v: 0.0 if v in ('null','') else float(v)
PRE=('2026-11-26','2026-12-06'); REC=('2026-12-07','2026-12-09')
out=[]
def P(*a): out.append(' '.join(str(x) for x in a))
def run(rows,keyf,title):
    G={'pre':collections.defaultdict(lambda:[0,0,0,0]),'rec':collections.defaultdict(lambda:[0,0,0,0])}
    for r in rows:
        w='pre' if PRE[0]<=r['date']<=PRE[1] else ('rec' if REC[0]<=r['date']<=REC[1] else None)
        if not w: continue
        k=keyf(r); g=G[w][k]
        g[0]+=num(r['cost']); g[1]+=num(r['impressions']); g[2]+=num(r['link_clicks']); g[3]+=num(r['offsite_conversions_fb_pixel_purchase'])
    T={w:[sum(v[i] for v in G[w].values()) for i in range(4)] for w in G}
    P(f'\n■ {title}（1日あたりの広告費の割合｜CPM｜クリック率｜1人呼ぶ値段｜Meta 購入÷クリック）')
    for k in sorted(set(G['pre'])|set(G['rec']), key=lambda k:-G['pre'][k][0]):
        a=G['pre'][k]; b=G['rec'][k]
        if a[0]/T['pre'][0]<0.01 and b[0]/T['rec'][0]<0.01: continue
        f=lambda g,t: f"{g[0]/t[0]*100:4.1f}%｜{g[0]/g[1]*1000 if g[1] else 0:5.0f}｜{g[2]/g[1]*100 if g[1] else 0:4.2f}%｜{g[0]/g[2] if g[2] else 0:4.0f}円｜{g[3]/g[2]*100 if g[2] else 0:4.2f}%（{g[3]:.0f}件）"
        P(f"  {k}: 前 {f(a,T['pre'])} → 直近 {f(b,T['rec'])}")
    # 割合の分と中の分（表示の割合で重みをそろえる）
    def tot(G0,wts):   # wts: 各区分の広告費の割合を固定し、CPM・CTR・購入/クリックを G0 から取る
        cost=imp=clk=pur=0
        for k,wt in wts.items():
            g=G0.get(k)
            if not g or not g[1] or not g[2]: continue
            c=wt; i=c/(g[0]/g[1]); cl=i*g[2]/g[1]; pu=cl*g[3]/g[2]
            cost+=c; imp+=i; clk+=cl; pur+=pu
        return cost/imp*1000, clk/imp, cost/clk, pur/clk
    wpre={k:v[0]/T['pre'][0] for k,v in G['pre'].items()}; wrec={k:v[0]/T['rec'][0] for k,v in G['rec'].items()}
    a=tot(G['pre'],wpre); m=tot(G['pre'],wrec); b=tot(G['rec'],wrec)
    P(f"  全体: CPM {a[0]:,.0f} → {b[0]:,.0f}（割合の分 ×{m[0]/a[0]:.3f}・中の分 ×{b[0]/m[0]:.3f}）／クリック率 {a[1]*100:.2f}% → {b[1]*100:.2f}%（割合 ×{m[1]/a[1]:.3f}・中 ×{b[1]/m[1]:.3f}）／1人呼ぶ値段 {a[2]:.0f} → {b[2]:.0f}円（割合 ×{m[2]/a[2]:.3f}・中 ×{b[2]/m[2]:.3f}）／購入÷クリック {a[3]*100:.2f}% → {b[3]*100:.2f}%（割合 ×{m[3]/a[3]:.3f}・中 ×{b[3]/m[3]:.3f}）")
pl=load('meta_place_1126_1209_raw.json')
def pk(r):
    p=r['platform_position']; pp=r['publisher_platform']
    name={('instagram','feed'):'Instagram フィード',('instagram','instagram_reels'):'Instagram リール',('instagram','instagram_stories'):'Instagram ストーリーズ',
          ('facebook','feed'):'Facebook フィード',('facebook','facebook_reels'):'Facebook リール',('threads','threads_feed'):'Threads'}.get((pp,p),'その他')
    return name
run(pl,pk,'配置')
ag=load('meta_agegender_1126_1209_raw.json')
def ak(r):
    a=r['age']; a='18-34' if a in ('18-24','25-34') else a
    g={'female':'女性','male':'男性'}.get(r['gender'],'不明')
    return f"{g}{a}"
run(ag,ak,'年代×性別')
def ak2(r):
    a=r['age']; return '18-34' if a in ('18-24','25-34') else a
run(ag,ak2,'年代')
open('mix_1210.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
