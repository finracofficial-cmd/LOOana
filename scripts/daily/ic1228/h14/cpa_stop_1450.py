# -*- coding: utf-8 -*-
"""12/28 15時台 ユーザー「さげるのか停止するのか」「CPAで考えると今日は何が悪い？期待より」「よくしていく仕掛けや戦略」
今日は 14:51 の取得（rate_1450.py と同じ）。実力CPA は 12/21〜27（CLAUDE.md の表）。14日は data/daily。"""
import sys, math
sys.argv=['x','data/daily/daily_sales.csv','data/daily/daily_ad.csv','/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/pt_tmp.xlsx']; sys.path.insert(0,'scripts')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import product_tabs as P
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(int(k)+1))
#        実力CPA, 今日の広告費, 今日の注文
T={'油膜除去＆撥水ガラスクリーナー':(2153,7039,3),'クリップ式ソーラーセンサーライト':(2572,5876,1),'ナノガラス脱毛パッド':(2433,7744,1),
   'W固定スマホ車載ホルダー':(1887,7717,4),'4-in-1マルチクリーナー':(2184,5954,1),'ソーラー充電式トランクセンサーライト':(3806,7798,3),
   '快適マジックインソール':(4052,2745,0),'ワイド水切りワイパー':(2809,4674,2),'伸縮ガラスクリーナー':(3206,1547,1),'クリアビューレインガードフィルム':(3805,2414,2)}
out=['① 今日 0時〜14:51｜実力CPA（7日）｜今日の広告費｜実力どおりなら何件｜実際｜この数以下（以上）の確率']
E=O=0
for n,(c,a,o) in T.items():
    m=a/c; E+=m; O+=o
    pr=le(o,m) if o<m else 1-le(o-1,m)
    out.append(f"{n}｜{c:,}｜{a:,}｜{m:.1f}｜{o}｜{'以下' if o<m else '以上'} {pr:.0%}")
out.append(f"10商品の合計: 見込み {E:.1f}件 → 実際 {O}件・この数以下 {le(O,E):.0%}")
out.append('\n② 14日（12/14〜27）と7日（12/21〜27）の利益率・直近2日（12/26〜27）')
for n in T:
    s=P.series(n)
    def r(a,b):
        x=[q for q in s if a<=q['date']<=b]; S=sum(q['sales'] for q in x); Pf=sum(q['profit'] for q in x); return (Pf/S if S else None), Pf
    a14,p14=r('2026-12-14','2026-12-27'); a7,p7=r('2026-12-21','2026-12-27'); a2,p2=r('2026-12-26','2026-12-27')
    f=lambda v:'—' if v is None else f"{v:.0%}"
    out.append(f"{n}｜14日 {f(a14)}（{p14:+,.0f}）｜7日 {f(a7)}（{p7:+,.0f}）｜直近2日 {f(a2)}（{p2:+,.0f}）")
open('scripts/daily/ic1228/h14/cpa_stop_1450.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
