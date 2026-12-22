# -*- coding: utf-8 -*-
"""12/22 16時台 ユーザー「ほかにも僕の感覚とあなたのだしたデータでちがうものあればおしえてほしい」: 商品×日の倍率（全部の注文・決済手数料の前）を並べる。"""
import csv, sys, collections, datetime
R='/home/user/LOOana/'
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read()
g=dict(csv=csv,sys=sys,collections=collections,datetime=datetime,SALES=R+'data/daily/daily_sales.csv',AD=R+'data/daily/daily_ad.csv',SNAP=R+'data/budget-snapshots.csv',INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')],g); exec(src[src.index('def _mixed_qty'):src.index('def block(')],g)
def S(n): return {r['date']:(r['ad'],r['sales']-(r['cost'] or 0)) for r in g['series'](n)}
if __name__=='__main__':
    N=['2WAY防眩サンバイザー','伸縮ガラスクリーナー','ナノガラス爪やすり','ワイド水切りワイパー','クリアビューレインガードフィルム','快適マジックインソール','ナノガラス脱毛パッド','スマートノーズEMS美顔器','4-in-1マルチクリーナー','W固定スマホ車載ホルダー','ソーラー充電式トランクセンサーライト','油膜除去＆撥水ガラスクリーナー','高見えレザードアポケット','電動スピンスクラバー','360°マルチクリップ車載スマホホルダー']
    days=[(datetime.date(2026,11,27)+datetime.timedelta(k)).isoformat() for k in range(25)]
    print('日｜'+'｜'.join(n[:9] for n in N))
    ser={n:S(n) for n in N}
    for d in days: print(d[5:]+'｜'+'｜'.join(f"{ser[n][d][1]/ser[n][d][0]:.2f}({ser[n][d][0]/1000:.1f}k)" if d in ser[n] and ser[n][d][0]>500 else '-' for n in N))
