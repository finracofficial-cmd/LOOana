# -*- coding: utf-8 -*-
import io,contextlib,re,json,math,collections
g={}
with contextlib.redirect_stdout(io.StringIO()): exec(open('cartwhy_1223.py',encoding='utf-8').read().split("open('cartwhy_1223.txt'")[0],g)
rng,PS,PG,z,kind,R,OUT,T=[g[k] for k in('rng','PS','PG','z','kind','R','OUT','T')]
out=[]
def P(*a):
    s=' '.join(str(i) for i in a); out.append(s); print(s)
BE={'ナノガラス脱毛パッド','high-end-nose-massager-white'}
def grp(p): return '美容2' if p in BE else 'そのほか'
A=rng('2026-11-16','2026-12-11','W'); AE=rng('2026-11-21','2026-12-13','E')
def rate(ps,days):
    s=[0,0,0]
    for p in ps:
        v=PS(p,days)
        for i in range(3): s[i]+=v[i]
    return s
P('■ 4. 美容の2ページ（ナノガラス脱毛パッド・スマートノーズEMS美顔器）と、それ以外のページ（カートに入れる割合・来た100人の購入）')
rest=[p for p in PG if p not in BE]
for lab,ps in (('美容の2ページ',BE),('それ以外の全ページ',rest)):
    for n,dd in (('平日 11/16〜12/11',A),('平日 12/15〜18',rng('2026-12-15','2026-12-18','W')),('平日 12/21〜22',['2026-12-21','2026-12-22']),('土日 11/21〜12/13',AE),('土日 12/19〜20',['2026-12-19','2026-12-20'])):
        s=rate(ps,dd); P(' ',lab,n,f"来訪 {s[0]}・カート {s[1]}（{s[1]/s[0]:.2%}）・購入 {s[2]}（{s[2]/s[0]:.2%}）")
    a=rate(ps,A)
    for n,dd in (('12/15〜18',rng('2026-12-15','2026-12-18','W')),('12/21〜22',['2026-12-21','2026-12-22']),('12/15〜22 平日',rng('2026-12-15','2026-12-22','W'))):
        s=rate(ps,dd); P('   ',lab,n,f"カート z {z(s[1],s[0],a[1],a[0]):+.1f}（見込み {s[0]*a[1]/a[0]:.0f} → {s[1]}）・購入 z {z(s[2],s[0],a[2],a[0]):+.1f}（見込み {s[0]*a[2]/a[0]:.0f} → {s[2]}）")
P('\n■ 5. それ以外のページ: 12/21〜22 の内訳（ふだんの平日 11/16〜12/11 の割合で見込む・新しいページはそのページの出てから 12/20 まで）')
D2=['2026-12-21','2026-12-22']; rows=[]
for p in rest:
    b=PS(p,D2)
    if b[0]<15: continue
    a=PS(p,A)
    if a[0]<150: a=PS(p,[d for d in sorted(T) if '2026-12-15'<=d<='2026-12-20'])
    if a[0]<40: continue
    rows.append((b[0]*a[1]/a[0]-b[1],p,a,b))
for df,p,a,b in sorted(rows,reverse=True): P('  ',p[:40],f"{a[1]/a[0]:.1%} → {b[1]}/{b[0]}（{b[1]/b[0]:.1%}）見込み {b[0]*a[1]/a[0]:.1f}")
osr=R('shop_os_reg_ref_raw.json')
def table(key,col,days_all,top):
    S=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0]))
    for r in osr[key]['tableData']['rows']:
        x=S[r[col]][r['day']]
        for i,c in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): x[i]+=int(r[c])
    return S
def ss(S,k,days):
    s=[0,0,0]
    for d in days:
        if d in S[k]:
            for i in range(3): s[i]+=S[k][d][i]
    return s
P('\n■ 6. 広告から来た人: 端末・入口（カートの割合）平日 11/16〜12/11 → 12/15〜18 → 12/21〜22 ｜ 土日 11/21〜12/13 → 12/19〜20')
for key,col in (('os','session_device_os'),('ref','referrer_name')):
    S=table(key,col,None,None)
    for k in sorted(S,key=lambda k:-ss(S,k,A)[0])[:5]:
        v=[ss(S,k,x) for x in (A,rng('2026-12-15','2026-12-18','W'),D2,AE,['2026-12-19','2026-12-20'])]
        P('  ',k,' → '.join(f"{x[1]/x[0]:.1%}({x[0]})" if x[0] else '—' for x in v[:3]),'｜',' → '.join(f"{x[1]/x[0]:.1%}({x[0]})" if x[0] else '—' for x in v[3:]))
# 地域
S=table('reg','session_region',None,None)
KA={'Tokyo','Kanagawa','Saitama','Chiba','Ibaraki','Tochigi','Gunma'}
P('\n■ 7. 地域（広告から来た人・平日 12/01〜12/11 → 12/15〜22）')
A3=rng('2026-12-01','2026-12-11','W'); B3=rng('2026-12-15','2026-12-22','W')
tot=collections.defaultdict(lambda:[[0,0,0],[0,0,0]])
for k in S:
    n=('関東' if k in KA else ('海外・不明' if k in (None,'') else 'それ以外'))
    for j,dd in enumerate((A3,B3)):
        v=ss(S,k,dd)
        for i in range(3): tot[n][j][i]+=v[i]
for n,(x,y) in tot.items(): P('  ',n,f"{x[1]/x[0]:.2%}({x[0]}) → {y[1]/y[0]:.2%}({y[0]})" if x[0] and y[0] else '')
print(sorted(((ss(S,k,A3)[0],k) for k in S),key=lambda t:-t[0])[:12])
# 年代（Meta）
raw=json.load(open('meta_age_day_1005_1222_raw.json'))['data']['data'].splitlines()[1:]
M=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0]))
for l in raw:
    d,a,c,im,ck,at,pu=[x.strip() for x in l.split(',')]
    f=lambda v:0 if v=='null' else float(v)
    G='18〜34' if a in('18-24','25-34') else ('35〜44' if a=='35-44' else ('45以上' if a!='Unknown' else None))
    if not G or (d=='2026-10-08' and a=='25-34'): continue
    m=M[G][d]; m[0]+=f(ck); m[1]+=f(at); m[2]+=f(pu)
P('\n■ 8. 年代（Meta・クリック100人のカート｜購入）平日 11/16〜12/11 → 12/15〜18 → 12/21〜22 ｜ 土日 11/21〜12/13 → 12/19〜20')
for G in ('18〜34','35〜44','45以上'):
    v=[ss(M,G,x) for x in (A,rng('2026-12-15','2026-12-18','W'),D2,AE,['2026-12-19','2026-12-20'])]
    P('  ',G,' → '.join(f"{x[1]/x[0]*100:.1f}・{x[2]/x[0]*100:.2f}({x[0]:.0f})" for x in v[:3]),'｜',' → '.join(f"{x[1]/x[0]*100:.1f}・{x[2]/x[0]*100:.2f}({x[0]:.0f})" for x in v[3:]))
# 土日と平日の長い差
P('\n■ 9. 土日祝と平日の差（10/05〜12/20・12/14 除く）')
w=g['S'](rng('2026-10-05','2026-12-20','W')); e=g['S'](rng('2026-10-05','2026-12-20','E'))
P(f"  カート 平日 {w[1]/w[0]:.2%} ↔ 土日祝 {e[1]/e[0]:.2%}（×{(e[1]/e[0])/(w[1]/w[0]):.3f}・z {z(e[1],e[0],w[1],w[0]):+.1f}）／購入 {w[3]/w[0]:.2%} ↔ {e[3]/e[0]:.2%}（×{(e[3]/e[0])/(w[3]/w[0]):.3f}・z {z(e[3],e[0],w[3],w[0]):+.1f}）／カートのあと {w[3]/w[1]:.1%} ↔ {e[3]/e[1]:.1%}")
WK=g['W']; ks=[k for k in sorted(WK) if WK[k]['E'][0]]
P('  週ごとの 土日÷平日（カート）:',' '.join(f"{k} ×{(WK[k]['E'][1]/WK[k]['E'][0])/(WK[k]['W'][1]/WK[k]['W'][0]):.2f}" for k in ks),'上の週',sum((WK[k]['E'][1]/WK[k]['E'][0])>(WK[k]['W'][1]/WK[k]['W'][0]) for k in ks),'/',len(ks))
open('cartwhy2_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
