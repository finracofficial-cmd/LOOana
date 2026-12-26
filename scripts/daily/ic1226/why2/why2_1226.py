# -*- coding: utf-8 -*-
"""12/26 12時台 ユーザー「なんでクリアビューとフックは高いんだ？分析して」
1人呼ぶ値段の比 ＝ 相手（年代×性別／配置）の分 × 同じ相手の中の見せる値段 ÷ 同じ相手の中の押す割合。比べる相手＝同じ3日（12/24〜26途中）のアカウント全体。
数字は会話の記録から取り出した Meta の取得そのもの（転記しない）。"""
import json, math, re, glob, os
D=os.path.dirname(os.path.abspath(__file__))
def rd(f,k):
    t=json.load(open(f'{D}/{f}'))['data']['data'].splitlines()[1:]; out=[]
    for l in t:
        p=[x.strip() for x in l.split(',')]; n=[0.0 if x=='null' else float(x) for x in p[-4:]]; out.append((tuple(p[:-4]),n))
    return out
def tot(d): return [sum(v[i] for v in d.values()) for i in range(4)]
def add(d,k,n):
    v=d.setdefault(k,[0]*4)
    for i in range(4): v[i]+=n[i]
def rng(k): # クリック数のぶれ（およそ95%）
    lo=max(k-2*math.sqrt(k),1); return k+2*math.sqrt(k)+1,lo
out=[]
for nm,fa,fx in (('年代×性別','ads_age_raw.json','acct_age_raw.json'),('配置','ads_place_raw.json','acct_place_raw.json')):
    base={}; 
    for k,n in rd(fx,0): add(base,k,n)
    ads={}
    for k,n in rd(fa,0): add(ads.setdefault((k[0]+' '+k[1])[:14],{}),k[2:],n)
    B=tot(base); bc=B[0]/B[1]*1000; bt=B[2]/B[1]; bv=B[3]/B[1]
    out.append(f'■ {nm}  アカウント全体: CPM {bc:.0f}・CTR {bt:.2%}・1人 {B[0]/B[2]:.0f}円・3秒 {bv:.1%}・見た人が押す {B[2]/B[3]:.1%}')
    for a,d in ads.items():
        T=tot(d); c=T[0]/T[1]*1000; t=T[2]/T[1]
        ec=et=ev=0
        for k,v in d.items():
            b=base.get(k); 
            if not b or b[1]<50: b=B
            ec+=v[1]*b[0]/b[1]; et+=v[1]*b[2]/b[1]; ev+=v[1]*b[3]/b[1]
        ec=ec/T[1]*1000; et/=T[1]; ev/=T[1]
        out.append(f' {a}: 表示{T[1]:.0f} 広告費{T[0]:.0f} {T[2]:.0f}人 1人{T[0]/T[2]:.0f}円 CPM{c:.0f} CTR{t:.2%} 3秒{T[3]/T[1]:.1%} 押す{T[2]/T[3]:.1%}')
        out.append(f'   1人の比 ×{(c/t)/(bc/bt):.2f} ＝ 相手 ×{(ec/et)/(bc/bt):.2f}（CPM×{ec/bc:.2f}÷CTR×{et/bt:.2f}）× 同じ相手の CPM ×{c/ec:.2f} ÷ CTR ×{t/et:.2f}（見込み{et*T[1]:.1f}→{T[2]:.0f}人・3秒×{T[3]/T[1]/ev:.2f}・押す×{(T[2]/T[3])/(et/ev):.2f}）')
        if nm=='年代×性別':
            o=sum(v[1] for k,v in d.items() if k[0] in('55-64','65+'))/T[1]; out.append(f'   55歳以上の表示 {o:.0%}（全体 {sum(v[1] for k,v in base.items() if k[0] in ("55-64","65+"))/B[1]:.0%}）')
open(f'{D}/why2_1226.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
