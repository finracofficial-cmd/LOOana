# -*- coding: utf-8 -*-
"""12/22 ユーザー「なぜかわれなかったのかをぶんせきしてせいりして…なんで土日よくてこんな劣化したのかな、cpmもある？」
12/21（月）を 土日（12/19〜20）と平日（12/14〜18）に並べ、①広告の値段（見せる値段・押す割合）②届いた相手（年代×性別・配信面）
③来た人の動き（すぐ帰る割合・いた時間・カート）に分ける。入力はこのフォルダの raw と data/daily/daily_ad_video.csv。"""
import json, csv, collections, math
D21='2026-12-21'; WE=('2026-12-19','2026-12-20'); WD=tuple(f'2026-12-{d}' for d in (14,15,16,17,18))
def mrows(f):
    d=json.load(open(f)); t=d['data']['data']; lines=t.splitlines(); hdr=lines[0][lines[0].index('{')+1:lines[0].index('}')].split(',')
    out=[]
    for l in lines[1:]:
        r=next(csv.reader([l.strip()]))
        out.append({h:(None if v=='null' else v) for h,v in zip(hdr,r)})
    return out
def f(x): return float(x) if x not in (None,'') else 0.0
def agg(rows, key, days):
    A=collections.defaultdict(lambda:[0.0]*5)
    for r in rows:
        if r['date'] not in days: continue
        k=key(r); a=A[k]
        a[0]+=f(r['cost']); a[1]+=f(r['impressions']); a[2]+=f(r['link_clicks']); a[3]+=f(r['offsite_conversions_fb_pixel_add_to_cart']); a[4]+=f(r['offsite_conversions_fb_pixel_purchase'])
    return A
def tot(A): return [sum(v[i] for v in A.values()) for i in range(5)]
def line(name,t):
    c,i,l,a,p=t
    return f"{name}｜広告費 {c:,.0f}｜見せる値段 {c/i*1000:,.0f}円｜押す割合 {l/i:.2%}｜1人呼ぶ値段 {c/l:.0f}円｜Metaのカート÷クリック {a/l:.1%}｜Metaの購入÷クリック {p/l:.1%}"
def mix(old,new,label):
    """見せる値段（表示の割合で）とカート÷クリック（クリックの割合で）を、顔ぶれの分と同じ区分の中に分ける"""
    keys=[k for k in new if k in old and old[k][1]>0 and old[k][2]>0]
    O=tot(old); N=tot(new)
    imp_n=sum(new[k][1] for k in keys); clk_n=sum(new[k][2] for k in keys)
    cpm_mix=sum(new[k][1]/imp_n*old[k][0]/old[k][1] for k in keys)*1000
    atc_mix=sum(new[k][2]/clk_n*old[k][3]/old[k][2] for k in keys)
    ctr_mix=sum(new[k][1]/imp_n*old[k][2]/old[k][1] for k in keys)
    cpm_o=O[0]/O[1]*1000; cpm_n=N[0]/N[1]*1000; atc_o=O[3]/O[2]; atc_n=N[3]/N[2]; ctr_o=O[2]/O[1]; ctr_n=N[2]/N[1]
    # 区分の中の見込みカート（今日のクリック × 前の割合）と実際
    exp_atc=sum(new[k][2]*old[k][3]/old[k][2] for k in keys); act_atc=sum(new[k][3] for k in keys)
    z=(act_atc-exp_atc)/math.sqrt(exp_atc) if exp_atc>0 else 0
    return (f"  {label}: 見せる値段 ×{cpm_n/cpm_o:.2f}＝顔ぶれの分 ×{cpm_mix/cpm_o:.2f} × 同じ区分の中 ×{cpm_n/cpm_mix:.2f}｜"
            f"押す割合 ×{ctr_n/ctr_o:.2f}＝顔ぶれ ×{ctr_mix/ctr_o:.2f} × 中 ×{ctr_n/ctr_mix:.2f}｜"
            f"カート÷クリック ×{atc_n/atc_o:.2f}＝顔ぶれ ×{atc_mix/atc_o:.2f} × 中 ×{atc_n/atc_mix:.2f}（区分ごとの前の割合なら {exp_atc:.1f} → 実際 {act_atc:.0f}・{z:+.1f}σ）")
out=[]
P=print
def say(s=''): out.append(s)
# ① アカウント全体
AG=mrows('age_acct_1214_1221_raw.json')
say('■ ① アカウント全体（Meta）')
for name,days in (('平日 12/14〜18',WD),('土日 12/19〜20',WE),('12/21（月）',(D21,))):
    say('  '+line(name,tot(agg(AG,lambda r:(r['age'],r['gender']),days))))
k=lambda r:(r['age'],r['gender'])
say(mix(agg(AG,k,WE),agg(AG,k,(D21,)),'土日 → 12/21（年代×性別）'))
say(mix(agg(AG,k,WD),agg(AG,k,(D21,)),'平日 → 12/21（年代×性別）'))
PL=mrows('place_1214_1221_raw.json')
kp=lambda r:(r['publisher_platform'],r['platform_position'])
say(mix(agg(PL,kp,WE),agg(PL,kp,(D21,)),'土日 → 12/21（配信面）'))
# 45歳以上の割合
for name,days in (('平日',WD),('土日',WE),('12/21',(D21,))):
    A=agg(AG,k,days); t=tot(A); o45=sum(v[0] for kk,v in A.items() if kk[0] in ('45-54','55-64','65+'))
    say(f"  広告費のうち45歳以上 {name} {o45/t[0]:.0%}")
# ② 同じ広告どうしの見せる値段・押す割合（daily_ad_video.csv）
say(); say('■ ② 同じ広告どうし（12/14〜21 に毎日 1,000円以上使った広告だけ・平日 12/14〜18 を 100）')
V=collections.defaultdict(lambda:collections.defaultdict(lambda:[0.0,0.0,0.0]))
for r in csv.DictReader(open('../../../../data/daily/daily_ad_video.csv',encoding='utf-8')):
    if '2026-12-14'<=r['date']<=D21:
        v=V[r['ad_id']][r['date']]; v[0]+=f(r['cost']); v[1]+=f(r['imp']); v[2]+=f(r['link_clicks'])
days=[f'2026-12-{d}' for d in range(14,22)]
ads=[a for a,dd in V.items() if all(dd[d][0]>=1000 for d in days)]
base={a:[sum(V[a][d][i] for d in WD) for i in range(3)] for a in ads}
for d in days:
    w=sum(V[a][d][1] for a in ads)
    cpm=sum(V[a][d][1]/w*(V[a][d][0]/V[a][d][1])/(base[a][0]/base[a][1]) for a in ads)
    ctr=sum(V[a][d][1]/w*(V[a][d][2]/V[a][d][1])/(base[a][2]/base[a][1]) for a in ads)
    say(f"  {d[5:]}｜見せる値段 {cpm*100:.0f}｜押す割合 {ctr*100:.0f}｜1人呼ぶ値段 {cpm/ctr*100:.0f}（{len(ads)}本）")
# ③ 伸縮ガラスクリーナー・ワイド水切りワイパーの届いた相手
GW=mrows('age_gw_1214_1221_raw.json')
say(); say('■ ③ 伸縮ガラスクリーナー・ワイド水切りワイパー（Meta・年代×性別）')
PREV=tuple(f'2026-12-{d}' for d in range(14,21))
for c in ('伸縮ガラスクリーナー','ワイド水切りワイパー'):
    rows=[r for r in GW if r['adcampaign_name']==c]
    for name,dd in (('12/14〜20',PREV),('12/21',(D21,))): say('  '+line(f'{c} {name}',tot(agg(rows,k,dd))))
    say(mix(agg(rows,k,PREV),agg(rows,k,(D21,)),f'{c} 12/14〜20 → 12/21'))
    prow=[r for r in PL if r['adcampaign_name']==c]
    say(mix(agg(prow,kp,PREV),agg(prow,kp,(D21,)),f'{c}（配信面）'))
# ④ 来た人の動き（Shopify）
Q=json.load(open('shop_quality_1208_1221_raw.json'))['data']
say(); say('■ ④ 来た人の動き（Shopify・着いたページ）: 来訪｜すぐ帰った割合｜いた時間（平均）｜カートに入れる割合｜購入')
for key,name in (('a','店全体'),('g','伸縮ガラスクリーナー'),('w','ワイド水切りワイパー')):
    R=Q[key]['tableData']['rows']
    def blk(days):
        s=sum(int(r['sessions']) for r in R if r['day'] in days); c=sum(int(r['sessions_with_cart_additions']) for r in R if r['day'] in days)
        b=sum(float(r['bounce_rate'])*int(r['sessions']) for r in R if r['day'] in days)/s; t=sum(float(r['average_session_duration'])*int(r['sessions']) for r in R if r['day'] in days)/s
        o=sum(int(r['sessions_that_completed_checkout']) for r in R if r['day'] in days)
        return s,b,t,c/s,o
    for nm,dd in (('12/08〜18',tuple(r['day'] for r in R if r['day']<='2026-12-18')),('土日 12/19〜20',WE),('12/21',(D21,))):
        s,b,t,cr,o=blk(dd); say(f"  {name} {nm}｜来訪 {s}｜すぐ帰った {b:.1%}｜いた時間 {t:.0f}秒｜カート {cr:.1%}｜購入 {o}")
# 伸縮ガラスクリーナーの広告ごと（utm_content）
say(); say('■ ⑤ 伸縮ガラスクリーナーのページ（広告ごと・Shopify）: 12/14〜20 ↔ 12/21')
NM={'52565416390412':'主 広告A','52574893796212':'sabu 広告A','52593676978812':'sabu 3','52590122221812':'主 広告C','Facebook_UA':'カタログ全部（テスト）',None:'印なし'}
GU=Q['gu']['tableData']['rows']
for u,nm in NM.items():
    for lab,dd in (('12/14〜20',PREV),('12/21',(D21,))):
        rs=[r for r in GU if r['utm_content']==u and r['day'] in dd]
        s=sum(int(r['sessions']) for r in rs)
        if not s: continue
        c=sum(int(r['sessions_with_cart_additions']) for r in rs); o=sum(int(r['sessions_that_completed_checkout']) for r in rs)
        b=sum(float(r['bounce_rate'])*int(r['sessions']) for r in rs)/s; t=sum(float(r['average_session_duration'])*int(r['sessions']) for r in rs)/s
        say(f"  {nm} {lab}｜来訪 {s}｜すぐ帰った {b:.0%}｜いた時間 {t:.0f}秒｜カート {c}（{c/s:.1%}）｜購入 {o}")
say(); say('■ ⑥ 伸縮ガラスクリーナーのページ（端末×入口・Shopify）: 12/14〜20 ↔ 12/21')
GD=Q['gd']['tableData']['rows']
for os_,ref in (('iOS','instagram'),('iOS','facebook'),('Android','instagram'),('Android','facebook'),('iOS',None)):
    for lab,dd in (('12/14〜20',PREV),('12/21',(D21,))):
        rs=[r for r in GD if r['session_device_os']==os_ and r['referrer_name']==ref and r['day'] in dd]
        s=sum(int(r['sessions']) for r in rs)
        if not s: continue
        c=sum(int(r['sessions_with_cart_additions']) for r in rs); o=sum(int(r['sessions_that_completed_checkout']) for r in rs)
        b=sum(float(r['bounce_rate'])*int(r['sessions']) for r in rs)/s; t=sum(float(r['average_session_duration'])*int(r['sessions']) for r in rs)/s
        say(f"  {os_}・{ref or '入口なし'} {lab}｜来訪 {s}｜すぐ帰った {b:.0%}｜いた時間 {t:.0f}秒｜カート {c}（{c/s:.1%}）｜購入 {o}")
open('why_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
