# -*- coding: utf-8 -*-
"""12/22 14時台: 予算を上げた／下げた日の「利益が1日何円動いたか」。marginal_fix_1222.py の数え方（後3日・すぐ戻した件も落とさない）をそのまま使う。
くらべる相手（もし変えていなかったら）＝ 広告費は直前3日の1日平均のまま・粗利÷広告費は 前21〜8日 の値 ×（同じ日のほかの商品の動き）。"""
import sys, io, contextlib, random
sys.argv=['x','3','15']
src=open('marginal_fix_1222.py',encoding='utf-8').read()
src=src[:src.index("for span,(s,e_) in")]
g={}
with contextlib.redirect_stdout(io.StringIO()): exec(src,g)
ev,prods,allday,agg,sh,OUT=g['ev'],g['prods'],g['allday'],g['agg'],g['sh'],g['OUT_DAY']
out=[]
def P(s): out.append(s); print(s)
def eff(e):
    n,d=e['n'],e['d']; k=len(e['post'])
    pre=[sh(d,-i) for i in (3,2,1)]; pre=[x for x in pre if x not in OUT]
    sp0=agg(n,pre)[0]/len(pre); sp1=e['p'][0]/k
    r0=e['res']['B(前21〜8日)']['roas_exp']; r1=e['p'][4]/e['p'][0]
    return (sp1*(r1-1)-sp0*(r0-1), sp0, sp1, r0, r1)
for s,t in (('2026-07-19','2026-12-19'),('2026-10-01','2026-12-19'),('2026-11-25','2026-12-19')):
    E={'上げた':[],'下げた':[]}
    for n in prods:
        for d in allday:
            if s<=d<=t:
                x=ev(n,d,'chg')
                if x: E['上げた' if x['r']>1 else '下げた'].append(eff(x))
    P(f'■ {s[5:]}〜{t[5:]}')
    for k,L in E.items():
        m=sum(x[0] for x in L)/len(L); random.seed(2)
        b=sorted(sum(random.choice(L)[0] for _ in L)/len(L) for _ in range(2000))
        up=sum(1 for x in L if x[0]>0)
        sp0=sum(x[1] for x in L)/len(L); sp1=sum(x[2] for x in L)/len(L)
        P(f"  {k}: {len(L)}件｜広告費/日 {sp0:,.0f} → {sp1:,.0f}円｜粗利÷広告費 見込み {sum(x[1]*x[3] for x in L)/sum(x[1] for x in L):.2f} → 実際 {sum(x[2]*x[4] for x in L)/sum(x[2] for x in L):.2f}｜利益/日の差 1件あたり {m:+,.0f}円（90%の幅 {b[100]:+,.0f}〜{b[1900]:+,.0f}）｜利益が増えた件 {up}/{len(L)}")
open('profit_effect_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
# --- 直前7日の倍率で分ける（10/01〜12/19）。控えめな数え方も出す＝「変えなくても、変えた後と同じ効率だった」と置いて、広告費の差の分だけを利益の差とみる
def r7(n,d):
    a=agg(n,[x for x in (sh(d,-i) for i in range(1,8)) if x not in OUT]); return a[4]/a[0] if a[0] else 0
P('■ 直前7日の倍率で分ける（10-01〜12-19・後3日）')
rows=[]
for n in prods:
    for d in allday:
        if '2026-10-01'<=d<='2026-12-19':
            x=ev(n,d,'chg')
            if x:
                t=eff(x); rows.append((x['r'],r7(n,d),t[0],(t[2]-t[1])*(t[4]-1),t[1],t[2],t[3],t[4]))
def line(k,L):
    if len(L)<5: P(f'  {k}: {len(L)}件（少ない）'); return
    f=lambda i: sum(x[i] for x in L)/len(L)
    random.seed(3); b=sorted(sum(random.choice(L)[2] for _ in L)/len(L) for _ in range(2000)); c=sorted(sum(random.choice(L)[3] for _ in L)/len(L) for _ in range(2000))
    P(f"  {k}: {len(L)}件｜広告費/日 {f(4):,.0f} → {f(5):,.0f}｜見込み {sum(x[4]*x[6] for x in L)/sum(x[4] for x in L):.2f} → 実際 {sum(x[5]*x[7] for x in L)/sum(x[5] for x in L):.2f}｜利益/日の差 {f(2):+,.0f}円（{b[100]:+,.0f}〜{b[1900]:+,.0f}）｜控えめ {f(3):+,.0f}円（{c[100]:+,.0f}〜{c[1900]:+,.0f}）")
dn=[x for x in rows if x[0]<1]; up=[x for x in rows if x[0]>1]
line('下げた 全部',dn); line('　下げた・7日 1.5 以上',[x for x in dn if x[1]>=1.5]); line('　下げた・7日 1.25〜1.5',[x for x in dn if 1.25<=x[1]<1.5]); line('　下げた・7日 1.25 未満',[x for x in dn if x[1]<1.25])
line('上げた 全部',up); line('　上げた・7日 1.86 以上',[x for x in up if x[1]>=1.86]); line('　上げた・7日 1.5〜1.86',[x for x in up if 1.5<=x[1]<1.86]); line('　上げた・7日 1.5 未満',[x for x in up if x[1]<1.5])
open('profit_effect_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
# --- もう一段控えめ: 広告以外の注文の分（印つきだけの倍率 ÷ 全部の注文の倍率 ＝ 1.34÷1.51 ＝ 0.887・cutline_tag_1222.txt）と決済手数料（粗利の約4.5%）を引いた倍率で、広告費の差の分だけを数える
Fk=0.887*0.955
def cons(L): return sum((x[5]-x[4])*(x[7]*Fk-1) for x in L)/len(L)
hi=[x for x in dn if x[1]>=1.25]; lo=[x for x in dn if x[1]<1.25]
P(f"■ 下げた・7日 1.25 以上 {len(hi)}件: 広告費の差の分だけ {sum(x[3] for x in hi)/len(hi):+,.0f}円/日 → 広告以外の注文と手数料も引くと {cons(hi):+,.0f}円/日")
P(f"  下げた・7日 1.25 未満 {len(lo)}件: {sum(x[3] for x in lo)/len(lo):+,.0f}円/日 → {cons(lo):+,.0f}円/日（下げて損はほぼ無い）")
P(f"  上げた {len(up)}件: {sum(x[3] for x in up)/len(up):+,.0f}円/日 → {cons(up):+,.0f}円/日（上げても利益はほとんど増えない）")
open('profit_effect_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
