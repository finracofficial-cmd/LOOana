# -*- coding: utf-8 -*-
"""12/25 ユーザー「ナノガラス・スマホホルダー・ガラスクリーナーは広告毎になにをしたらいい？ 広告毎の比較は昨日の倍率も出さなきゃ意味ない。
ドアポケット・クリアビューは動画変更？ ワイパーは停止？ なんで需要かれたんだろう？」
広告1本ずつ: 昨日・7日・その前の7日・出しはじめ（いちばん押された14日）で CPM・CTR・1人呼ぶ値段・CVR・倍率。
倍率（目安）＝印つきの売上 × 商品の7日の粗利率 ÷ 広告費。印の無い注文は入らない＝広告どうしの比べ用。"""
import csv, collections, datetime as dt, math
END='2026-12-24'; d0=dt.date.fromisoformat(END)
def W(a,b): return [(d0-dt.timedelta(days=i)).isoformat() for i in range(a,b-1,-1)]
GM={'ナノガラス脱毛パッド':.81,'W固定スマホ車載ホルダー':.70,'伸縮ガラスクリーナー':.745,'ワイド水切りワイパー':.75,'高見えレザードアポケット':.83,'クリアビューレインガードフィルム':.79}
sec=False
for l in open('scripts/daily/o1224/prod_profit_1224.txt',encoding='utf-8'):
    if l.startswith('■ 7日'): sec=True; continue
    if sec and '｜' in l:
        f=l.strip().split('｜')
        try:
            s,c=float(f[2].replace(',','')),float(f[3].replace(',',''))
            if f[0] in GM: GM[f[0]]=(s-c)/s
        except Exception: pass
AL={'52575817432012':'52550574687012','52575817434812':'52550574687012','52585522589612':'52565416390412','52585522590812':'52585513475212','52592442991012':'52592441998612',
    '52594583789212':'52594583319612','52594298111812':'52594297757812','52594631417812':'52594630965612'}
A=collections.defaultdict(lambda:collections.defaultdict(lambda:[0.0]*7))
for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')):
    x=A[r['ad_id']][r['date']]
    for i,k in enumerate(('cost','imp','link_clicks','video_3s')): x[i]+=float(r[k] or 0)
for r in csv.DictReader(open('data/daily/daily_utm_content.csv',encoding='utf-8')):
    a=AL.get(r['utm_content'],r['utm_content'])
    x=A[a][r['date']]; x[4]+=float(r['orders']); x[5]+=float(r['gross'])-abs(float(r['disc'])); x[6]+=float(r['items'])
def S(ids,ds): return [sum(A[i][d][k] for i in ids for d in ds if d in A[i]) for k in range(7)]
out=[]
def row(tag,x,gm):
    c,im,k,v,o,s,_=x
    if c<1: return f'  {tag}｜広告費なし'
    r=s*gm/c
    return (f'  {tag}｜広告費 {c:,.0f}｜CPM {c/im*1000:,.0f}｜CTR {k/im:.2%}｜3秒 {v/im:.0%}・見た人が押す {k/v if v else 0:.1%}｜1人 {c/k if k else 0:.0f}円｜注文 {o:.0f}・CVR {o/k if k else 0:.1%}｜'
            f'1人から残る粗利 {s*gm/k if k else 0:.0f}円｜倍率 {r:.2f}｜利益 {s*gm-c:+,.0f}')
ADS=[('ナノガラス脱毛パッド',[('２（広告A）',['6982375685008']),('冬テスト（広告A）',['52591064841012'])]),
 ('W固定スマホ車載ホルダー',[('主（広告A）',['52550574687012']),('-sab（広告B）',['52576417698612'])]),
 ('伸縮ガラスクリーナー',[('主（広告C・今）',['52590122221812']),('主（広告A・12/23停止）',['52565416390412']),('sabu（広告B・今）',['52594630965612']),('sabu（広告A・12/24停止）',['52574893796212'])]),
 ('高見えレザードアポケット',[('広告C（今）',['52594297757812']),('広告B（停止）',['52593667485212']),('広告A（停止）',['52592748447212'])]),
 ('クリアビューレインガードフィルム',[('広告C（今）',['52594583319612']),('コピーの広告B（停止）',['52593672799012']),('前の広告B（停止）',['52587770019812'])]),
 ('ワイド水切りワイパー',[('広告A（今）',['52583270619612']),('広告B（停止）',['52585526941412'])])]
for p,L in ADS:
    out.append(f'■ {p}（粗利率 {GM[p]:.0%}）')
    for n,ids in L:
        out.append(f' {n}')
        for t,ds in (('昨日 12/24',W(0,0)),('3日 12/22〜24',W(2,0)),('7日 12/18〜24',W(6,0)),('前の7日 12/11〜17',W(13,7)),('その前 12/04〜10',W(20,14)),('11/20〜12/03',W(34,21)),('11/06〜19',W(48,35))):
            x=S(ids,ds)
            if x[0]>=1000: out.append(row(t,x,GM[p]))
open('scripts/daily/ic1225/fix/fix_1225.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
