# -*- coding: utf-8 -*-
"""12/28 15時台 ユーザー「CRかえただけでよくなるの？」「動画でなおるの？」
20%未満の5商品について、14〜8日前（12/07〜13）→ 7日（12/21〜27）で、利益率の下がりを
「1人呼ぶ値段（広告の側＝動画で動かせうる）」と「来た1人から残る粗利（買われ方の側＝動画では直りにくい）」に分ける。
広告費・クリックは daily_ad_video.csv（キャンペーン名を product_tabs と同じくまとめる）、粗利は product_tabs.series。"""
import sys, io, contextlib, csv, collections
sys.argv=['x','data/daily/daily_sales.csv','data/daily/daily_ad.csv','/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/pt_tmp.xlsx']; sys.path.insert(0,'scripts')
with contextlib.redirect_stdout(io.StringIO()): import product_tabs as P
C=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0]))
for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')):
    k=P._camp(r['campaign']); C[k][r['date']][0]+=float(r['cost']); C[k][r['date']][1]+=int(r['link_clicks'] or 0)
W={'前':('2026-12-07','2026-12-13'),'今':('2026-12-21','2026-12-27')}
out=['商品｜期間｜広告費｜押した人｜1人呼ぶ値段｜来た1人から残る粗利（粗利÷押した人）｜利益率']
for n in ['ソーラー充電式トランクセンサーライト','快適マジックインソール','ワイド水切りワイパー','伸縮ガラスクリーナー','クリアビューレインガードフィルム','ナノガラス脱毛パッド']:
    s=P.series(n); res={}
    for k,(a,b) in W.items():
        x=[q for q in s if a<=q['date']<=b]; S=sum(q['sales'] for q in x); G=S-sum(q['cost'] or 0 for q in x)
        ad=sum(v[0] for d,v in C[n].items() if a<=d<=b); cl=sum(v[1] for d,v in C[n].items() if a<=d<=b)
        if not cl: out.append(f"{n}｜{k}｜—"); continue
        res[k]=(ad/cl,G/cl); out.append(f"{n}｜{k} {a[5:]}〜{b[5:]}｜{ad:,.0f}｜{cl}｜{ad/cl:.0f}円｜{G/cl:.0f}円｜{(G-ad)/S:.0%}")
    if len(res)==2:
        c0,g0=res['前']; c1,g1=res['今']
        out.append(f"   → 呼ぶ値段 ×{c1/c0:.2f}・残る粗利 ×{g1/g0:.2f}（倍率 {g0/c0:.2f} → {g1/c1:.2f}）")
open('scripts/daily/ic1228/h14/why_weak_1520.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
