# -*- coding: utf-8 -*-
"""12/03 ユーザーの商品ごとの質問に答えるための数字: 直近7日の日ごとの 倍率・利益・消化（広告費÷その日の最終日予算）。an1203.py の関数をそのまま使う"""
import io, contextlib
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/an1203.py').read(), g)
W, A, ALLD, MAP, bud, BCAMP = g['W'], g['A'], g['ALLD'], g['MAP'], g['bud'], g['BCAMP']
D7 = ALLD[-7:]
for n in ['ワイド水切りワイパー', 'ナノガラス脱毛パッド', '2WAY防眩サンバイザー', 'クリアビューレインガードフィルム', '4-in-1マルチクリーナー', '快適マジックインソール', 'ナノガラス爪やすり', '裏起毛タッチ防寒グローブ', '360°マルチクリップ車載スマホホルダー', '伸縮ガラスクリーナー', 'ビジュアル耳かき']:
    camp = MAP.get(n, n); cells = []; sa = sb = 0
    for d in D7:
        N, Q, K = W([d]); a = A([d], n); s = N.get(n, 0); k = K.get(n, 0); b = bud(camp, d)
        if not a: cells.append(f'{d[5:]} —'); continue
        sa += a; sb += b
        cells.append(f"{d[5:]} {(s-k)/a:.2f}・{s-k-a:+,.0f}・{Q.get(n,0)}個・消化{a/b:.0%}（予算{b:,}）" if b else f"{d[5:]} {(s-k)/a:.2f}・{s-k-a:+,.0f}・{Q.get(n,0)}個")
    N, Q, K = W(D7); a7 = A(D7, n); s7 = N.get(n, 0); k7 = K.get(n, 0)
    N3, Q3, K3 = W(D7[-3:]); a3 = A(D7[-3:], n)
    b3 = sum(bud(camp, d) for d in D7[-3:] if A([d], n))
    print(f"■ {n}: 7日 倍率 {(s7-k7)/a7:.2f}・利益 {s7-k7-a7:+,.0f}（{(s7-k7-a7)/7:+,.0f}/日）・{Q.get(n,0)}個｜7日の消化 {sa/sb:.0%}｜直近3日の消化 {a3/b3:.0%}" if a7 else f'■ {n}: なし')
    for c in cells: print('   ', c)
