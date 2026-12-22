# -*- coding: utf-8 -*-
# 美容の2商品だけ落ちた理由の切り分け①: 若い人全体の話か、美容の商品の話か（Meta 11/25〜12/14 → 12/15〜12/22・クリックあたり購入/カート・Meta 計上）
import json, collections, math, os
D=os.path.dirname(os.path.abspath(__file__))+'/'
def rd(f):
    t=json.load(open(D+f,encoding='utf-8'))['data']['data'].splitlines(); h=t[0][t[0].index('{')+1:t[0].index('}')].split(',')
    return [{k:(x.strip('"') if x!='null' else '0') for k,x in zip(h,l.strip().split(','))} for l in t[1:]]
A,B=rd('meta_ag_1125_1214_raw.json'),rd('meta_ag_1215_1222_raw.json')
BE={'ナノガラス脱毛パッド','スマートノーズEMS美顔器v2'}
RUN={'伸縮ガラスクリーナー','W固定スマホ車載ホルダー','4-in-1マルチクリーナー','ワイド水切りワイパー','快適マジックインソール v3','快適マジックインソール v4','クリアビューレインガードフィルムv2'}
Y={'18-24','25-34'}; M={'35-44'}; O={'45-54','55-64','65+'}
def s(R,camp,age,gen=('male','female')):
    v=[0.0]*4
    for r in R:
        if r['adcampaign_name'] in camp and r['age'] in age and r['gender'] in gen:
            for i,k in enumerate(('link_clicks','offsite_conversions_fb_pixel_add_to_cart','offsite_conversions_fb_pixel_purchase','cost')): v[i]+=float(r[k])
    return v
out=[]
def z(a,na,b,nb):
    p=(a+b)/(na+nb); return (b/nb-a/na)/math.sqrt(p*(1-p)*(1/na+1/nb))
def ln(t,camp,age,gen=('male','female')):
    a,b=s(A,camp,age,gen),s(B,camp,age,gen)
    out.append(f"  {t}: クリック {a[0]:,.0f}→{b[0]:,.0f}｜カート {a[1]/a[0]*100:.1f}→{b[1]/b[0]*100:.1f}%（z {z(a[1],a[0],b[1],b[0]):+.1f}）｜購入 {a[2]/a[0]*100:.2f}→{b[2]/b[0]*100:.2f}%（z {z(a[2],a[0],b[2],b[0]):+.1f}・見込み {b[0]*a[2]/a[0]:.0f}→{b[2]:.0f}件）")
out.append('■ 年代 × 商品（美容＝ナノガラス脱毛パッド・スマートノーズEMS美顔器 v2／ほか＝続けて出している車・掃除・足の6商品）')
for t,c in (('美容',BE),('ほか',RUN)):
    for u,g in (('18〜34歳',Y),('35〜44歳',M),('45歳以上',O)): ln(f'{t}・{u}',c,g)
for c in sorted(BE):
    for u,g in (('18〜34歳 女性',('female',)),('18〜34歳 男性',('male',))): ln(f'{c}・{u}',{c},Y,g)
    ln(f'{c}・35歳以上',{c},M|O)
open(D+'whytwo_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
