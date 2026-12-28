# -*- coding: utf-8 -*-
"""12/28 15時台 ユーザー「4日だと統計的に意味ない？」「来た人が買わないのは何が想定される？需要がなくなった？」「今日は売れてないのに2万円近く儲かってる？広告費が少ないから？」"""
import sys, io, contextlib, csv, collections, json, re
sys.argv=['x','data/daily/daily_sales.csv','data/daily/daily_ad.csv','/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/pt_tmp.xlsx']; sys.path.insert(0,'scripts')
with contextlib.redirect_stdout(io.StringIO()): import product_tabs as P
out=[]
# ③ 0〜14時台どうし（Shopify 15:2x の取得を転記・今日の14時台は 14:51 まで／広告費は保存した時間別〔今日は 14:51 のキャンペーン合計〕）
SH={'2026-12-21':(26,153360,5776),'2026-12-22':(17,108520,5772),'2026-12-23':(19,85620,0),'2026-12-24':(25,128190,4180),
    '2026-12-25':(32,199140,9605),'2026-12-26':(26,148380,5033),'2026-12-27':(31,171220,7317),'2026-12-28':(21,125440,6372)}
t=json.load(open('scripts/daily/ic1228/h10/meta_hourly_1215_1228_raw.json'))['data']['data']
AD=collections.Counter()
for d,h,c in re.findall(r"(2026-12-2\d),\"(\d\d):00:00[^\"]*\",(\d+)",t):
    if int(h)<=14: AD[d]+=int(c)
AD['2026-12-28']=64542
out.append('③ 0〜14時台｜注文｜売上(値引後)｜広告費｜売上÷広告費｜粗利の目安（原価27.5%で置いた）−広告費')
for d,(o,g,dc) in SH.items():
    s=g-dc; a=AD[d]
    out.append(f"{d[5:]}｜{o}｜{s:,}｜{a:,}｜{s/a:.2f}｜{s*0.725-a:+,.0f}")
# ② 店全体と商品の「来た1人から残る粗利」12/07〜13 → 12/21〜25 → 12/26〜27
C=collections.defaultdict(lambda:[0,0])
for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')):
    C[(P._camp(r['campaign']),r['date'])][0]+=float(r['cost']); C[(P._camp(r['campaign']),r['date'])][1]+=int(r['link_clicks'] or 0)
W=[('12/07〜13','2026-12-07','2026-12-13'),('12/21〜25','2026-12-21','2026-12-25'),('12/26〜27','2026-12-26','2026-12-27')]
NAMES=['伸縮ガラスクリーナー','ワイド水切りワイパー','クリアビューレインガードフィルム','ナノガラス脱毛パッド','W固定スマホ車載ホルダー','4-in-1マルチクリーナー','快適マジックインソール']
out.append('\n② 来た1人から残る粗利（粗利÷広告を押した人）｜'+'｜'.join(w[0] for w in W))
TOT=[[0,0] for _ in W]
for n in NAMES:
    s=P.series(n); row=[]
    for i,(lab,a,b) in enumerate(W):
        G=sum(q['sales']-(q['cost'] or 0) for q in s if a<=q['date']<=b)
        cl=sum(v[1] for (k,d),v in C.items() if k==n and a<=d<=b)
        TOT[i][0]+=G; TOT[i][1]+=cl
        row.append(f"{G/cl:.0f}円（{cl}人）" if cl else '—')
    out.append(n+'｜'+'｜'.join(row))
out.append('7商品の合計｜'+'｜'.join(f"{g/c:.0f}円" for g,c in TOT))
open('scripts/daily/ic1228/h15/q3_1530.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
