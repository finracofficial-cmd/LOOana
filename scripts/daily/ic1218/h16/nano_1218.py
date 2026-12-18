# -*- coding: utf-8 -*-
"""12/18 16時台: ナノガラス脱毛パッド・スマートノーズEMS美顔器のページのカートの日ごと。12/15 夕方にページへ足した部品（安心の4項目 16:07・口コミのボタン 17:15）の前後も見る。
数字は保存した取得結果から読む。12/18 は 16:4x までの途中。"""
import json, math
D = json.load(open('shop_nano_nose_pages_raw.json'))['data']
def ple(k, lam): return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(int(k) + 1))
out = []; P = out.append
for key, nm in (('nd', 'ナノガラス脱毛パッド'), ('sd', 'スマートノーズEMS美顔器')):
    R = D[key]['tableData']['rows']
    P(f'■ {nm} のページ 日ごと: 来訪｜カート（割合）｜購入')
    P('  '.join(f"{r['day'][5:]} {r['sessions']}｜{r['sessions_with_cart_additions']}（{int(r['sessions_with_cart_additions'])/int(r['sessions']):.1%}）｜{r['sessions_that_completed_checkout']}" for r in R[-10:]))
    A = [r for r in R if r['day'] <= '2026-12-15']; B = [r for r in R if r['day'] >= '2026-12-16']
    sa = sum(int(r['sessions']) for r in A); ca = sum(int(r['sessions_with_cart_additions']) for r in A); ba = sum(int(r['sessions_that_completed_checkout']) for r in A)
    sb = sum(int(r['sessions']) for r in B); cb = sum(int(r['sessions_with_cart_additions']) for r in B); bb = sum(int(r['sessions_that_completed_checkout']) for r in B)
    P(f"11/27〜12/15: 来訪 {sa}・カート {ca}（{ca/sa:.2%}）・購入 {ba}（{ba/sa:.2%}）｜12/16〜12/18: 来訪 {sb}・カート {cb}（{cb/sb:.2%}・見込み {sb*ca/sa:.1f}・この数以下 {ple(cb, sb*ca/sa):.2%}）・購入 {bb}（{bb/sb:.2%}・見込み {sb*ba/sa:.1f}・この数以下 {ple(bb, sb*ba/sa):.1%}）")
    lows = [f"{r['day'][5:]} {int(r['sessions_with_cart_additions'])/int(r['sessions']):.1%}" for r in A if int(r['sessions_with_cart_additions'])/int(r['sessions']) < 0.045]
    P('11/27〜12/15 でカートの割合が 4.5% 未満だった日: ' + ('・'.join(lows) if lows else 'なし'))
H = [r for r in D['nh']['tableData']['rows'] if r['day'] == '2026-12-15']
for lab, f in (('12/15 0〜16時台（部品を足す前）', lambda h: h <= 16), ('12/15 17〜23時台（足したあと）', lambda h: h >= 17)):
    s = sum(int(r['sessions']) for r in H if f(int(r['hour_of_day']))); c = sum(int(r['sessions_with_cart_additions']) for r in H if f(int(r['hour_of_day'])))
    P(f"ナノガラス脱毛パッド {lab}: 来訪 {s}・カート {c}（{c/s:.1%}）")
P('■ ナノガラス脱毛パッドのページ: すぐ帰った割合｜平均の滞在（秒）')
P('  '.join(f"{r['day'][5:]} {float(r['bounce_rate']):.0%}｜{float(r['average_session_duration']):.0f}" for r in D['ne']['tableData']['rows']))
open('nano_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
