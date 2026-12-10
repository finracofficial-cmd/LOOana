# -*- coding: utf-8 -*-
"""①同じ広告どうしの CPM・クリック率・1人呼ぶ値段（新しく出た広告の分を除く）②商品ごとの注文÷クリックの下がりが偶然で起きる確率（直前11日の割合で直近3日のクリックから見込む・ポアソン）"""
import collections, math, json, re
ROOT='/home/user/LOOana/scripts/daily/'
PRE=('2026-11-26','2026-12-06'); REC=('2026-12-07','2026-12-09')
G={'pre':collections.defaultdict(lambda:[0,0,0]),'rec':collections.defaultdict(lambda:[0,0,0])}
for l in open(ROOT+'o1209/ad_level_1026_1209.txt',encoding='utf-8'):
    if l[0]=='#' or l.startswith('date'): continue
    x=l.rstrip('\n').split(','); d=x[0]
    w='pre' if PRE[0]<=d<=PRE[1] else ('rec' if REC[0]<=d<=REC[1] else None)
    if not w: continue
    k=(x[1],x[2],x[3]); g=G[w][k]; g[0]+=float(x[4]); g[1]+=float(x[5]); g[2]+=float(x[6])
out=[]
def P(*a): out.append(' '.join(str(v) for v in a))
both=[k for k in G['rec'] if k in G['pre'] and G['pre'][k][1]>2000 and G['rec'][k][1]>500]
new=[k for k in G['rec'] if k not in both]
def s(ks,w):
    c=sum(G[w][k][0] for k in ks); i=sum(G[w][k][1] for k in ks); cl=sum(G[w][k][2] for k in ks); return c,i,cl
# 直近の表示で重みをそろえた比（各広告の比を表示で加重）
num=den=0; cpm_r=ctr_r=0
wsum=0; lc=0; lm=0
for k in both:
    a=G['pre'][k]; b=G['rec'][k]; wt=b[1]
    if not a[2] or not b[2]: continue
    lc+=wt*math.log((b[2]/b[1])/(a[2]/a[1])); lm+=wt*math.log((b[0]/b[1])/(a[0]/a[1])); wsum+=wt
c_,i_,cl_=s(both,'rec'); cn,inn,cln=s(new,'rec')
P('■ 同じ広告どうし（直前11日と直近3日の両方で配信のある広告',len(both),'本・直近の表示の',f"{i_/(i_+inn)*100:.0f}%）")
P(f"  クリック率 ×{math.exp(lc/wsum):.3f}・CPM ×{math.exp(lm/wsum):.3f}・1人呼ぶ値段 ×{math.exp((lm-lc)/wsum):.3f}")
P(f"  新しく出た広告（直近の表示の {inn/(i_+inn)*100:.0f}%）: クリック率 {cln/inn*100:.2f}%・CPM {cn/inn*1000:,.0f}・1人呼ぶ値段 {cn/cln:.0f}円 ↔ 同じ広告 {cl_/i_*100:.2f}%・{c_/i_*1000:,.0f}・{c_/cl_:.0f}円")
for k in sorted(new,key=lambda k:-G['rec'][k][1])[:8]:
    b=G['rec'][k]; P(f"    {k[0]}｜{k[1]}｜{k[2]}: 表示 {b[1]:,.0f}・クリック率 {b[2]/b[1]*100:.2f}%・1人 {b[0]/b[2] if b[2] else 0:.0f}円")
P('  広告ごと（直近の表示の多い順）: クリック率 前→直近（比）｜1人呼ぶ値段')
for k in sorted(both,key=lambda k:-G['rec'][k][1])[:14]:
    a=G['pre'][k]; b=G['rec'][k]
    P(f"    {k[0]}｜{k[1]}｜{k[2]}: {a[2]/a[1]*100:.2f}% → {b[2]/b[1]*100:.2f}%（×{(b[2]/b[1])/(a[2]/a[1]):.2f}）｜{a[0]/a[2]:.0f} → {b[0]/b[2]:.0f}円")
# ② 商品ごとの注文÷クリック
lines=open('drop_1210.txt',encoding='utf-8').read().split('\n')
P('\n■ 注文÷クリックの下がりは偶然か（直前11日の割合 × 直近3日のクリック ＝ 見込み、ポアソンでこの数以下の確率）')
def pois_le(k,lam): return sum(math.exp(-lam+i*math.log(lam)-math.lgamma(i+1)) for i in range(int(k)+1))
for l in lines:
    m=re.match(r'(.+?): 差 ([+-][\d,]+)  前 ([+-][\d,]+)｜([\d,]+)｜(\d+)｜([\d.]+)｜\d+円｜([\d.]+)%｜[\d.]+  → 直近 ([+-][\d,]+)｜([\d,]+)｜(\d+)｜([\d.]+)｜\d+円｜([\d.]+)%',l)
    if not m: continue
    n=m.group(1); pc=float(m.group(5)); po=float(m.group(6)); rc=float(m.group(10))*3; ro=round(float(m.group(11))*3)
    if pc<20 or rc<30: continue
    lam=rc*po/pc
    P(f"  {n}: 直近3日 クリック {rc:.0f}・注文 {ro}（見込み {lam:.1f}）→ この数以下 {pois_le(ro,lam)*100:.1f}%")
# 店全体
M={}
for l in open(ROOT+'o1209/meta_acct_daily_1004_1209.txt'):
    if l[0]=='#': continue
    x=l.strip().split(','); M[x[0]]=float(x[4])
sh=json.load(open('shop_1410_raw.json'))['data']; O={r['day']:int(r['orders']) for r in sh['o']['tableData']['rows']}
pd=[d for d in O if PRE[0]<=d<=PRE[1]]; rd=[d for d in O if REC[0]<=d<=REC[1]]
rate=sum(O[d] for d in pd)/sum(M[d] for d in pd); lam=rate*sum(M[d] for d in rd); ro=sum(O[d] for d in rd)
P(f"  店全体: 直近3日 クリック {sum(M[d] for d in rd):,.0f}・注文 {ro}（見込み {lam:.1f}）→ この数以下 {pois_le(ro,lam)*100:.1f}%")
open('sig_1210.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
