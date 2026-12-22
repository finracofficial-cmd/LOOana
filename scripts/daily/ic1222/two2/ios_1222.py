# -*- coding: utf-8 -*-
# iPhone の中身: 時間帯・ブラウザ・iOS の版（12/21〜22 と前）
import json,math,collections,os
T='/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/tool-results/toolu_01SNmTXdMJqAjkCaJHB8WtCJ.txt'
D=os.path.dirname(os.path.abspath(__file__))+'/'
if not os.path.exists(D+'shop_ios_raw.json'):
    o=json.load(open(T,encoding='utf-8')); json.dump({k:{'err':v['parseErrors'],'rows':(v['tableData'] or {}).get('rows',[])} for k,v in o['data'].items()},open(D+'shop_ios_raw.json','w',encoding='utf-8'),ensure_ascii=False)
S=json.load(open(D+'shop_ios_raw.json',encoding='utf-8'))
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(int(k)+1)) if m>0 else 1
out=[]; p=out.append; K=('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')
p('列の確認: '+'・'.join(f"{k} {len(v['rows'])}行 {v['err']}" for k,v in S.items()))
def tab(rows,key,title,mn):
    G=collections.defaultdict(lambda:[[0]*3,[0]*3])
    for r in rows:
        d=r['day'][:10]
        if d=='2026-12-14': continue
        for i,k in enumerate(K): G[key(r)][d>='2026-12-21'][i]+=int(r[k])
    p(title)
    for n,(a,b) in sorted(G.items(),key=lambda x:-x[1][1][0]):
        if b[0]<mn: continue
        if a[0]<mn: p(f"  {n}: 前は {a[0]}人だけ → {b[0]}人・カート {b[1]}・購入 {b[2]}"); continue
        p(f"  {n}: 取り分 {a[0]}→{b[0]}人・購入 {a[2]/a[0]*100:.2f}→{b[2]/b[0]*100:.2f}件（見込み {b[0]*a[2]/a[0]:.1f}→{b[2]}・以下 {le(b[2],b[0]*a[2]/a[0]):.1%}）・カート {b[0]*a[1]/a[0]:.1f}→{b[1]}（以下 {le(b[1],b[0]*a[1]/a[0]):.1%}）")
if S['b']['rows']: tab(S['b']['rows'],lambda r:r.get('session_device_browser') or 'なし','■ ブラウザ（0〜21時台・12/10〜20 → 12/21〜22）',30)
if S['v']['rows']: tab(S['v']['rows'],lambda r:r.get('session_device_os_version') or 'なし','■ iOS の版',30)
bl=lambda h:'0〜5' if h<=5 else '6〜10' if h<=10 else '11〜14' if h<=14 else '15〜18' if h<=18 else '19〜23'
H=collections.defaultdict(lambda: collections.defaultdict(lambda:[0]*3))
for r in S['h']['rows']:
    d=r['day'][:10]
    if d=='2026-12-14': continue
    w=d if d>='2026-12-17' else 'A'
    for i,k in enumerate(K): H[bl(int(r['hour_of_day']))][w][i]+=int(r[k])
p('■ iPhone の時間帯（カート 見込み→実際・購入 見込み→実際。見込みは 12/01〜12/16 の同じ時間帯の割合）')
for b in ('0〜5','6〜10','11〜14','15〜18','19〜23'):
    a=H[b]['A']; p(f"  {b}時台: "+'｜'.join(f"{d[8:]}日 {H[b][d][0]}人 {H[b][d][0]*a[1]/a[0]:.1f}→{H[b][d][1]}・{H[b][d][0]*a[2]/a[0]:.1f}→{H[b][d][2]}" for d in sorted(H[b]) if d!='A'))
open(D+'ios_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
