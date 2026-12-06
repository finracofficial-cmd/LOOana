# -*- coding: utf-8 -*-
"""12/06 ユーザー「過去の商品がいま出品してもまけちゃうのは、粗利が低いから？」「動画＝扱う商品ってこと？」
revive_1206.json（7/17〜12/05・広告を出した日だけ）から、止めた商品ごとに
 ①1個の粗利（売上−原価 ÷ 個数）②来た100人あたりの個数 ③来た1人から残る粗利（＝①×②）
 ④最初の14日の1人呼ぶ値段と倍率 ⑤いまの新しい広告の値段（136円）で当てはめた倍率 を並べる。"""
import json
J = json.load(open('scripts/daily/ic1206/revive/revive_1206.json'))
X = J['X']; rows = {r['n']: r for r in J['rows']}
NAMES = ['伸縮ワックス洗車ブラシ', '2WAYシートボックス', '高見えレザーヘッドレストフック', 'マグネットドアクッション', 'バランスケアスリッパ',
         '姿勢サポートチェア', 'ムダ毛シェーバー', 'ナノバブルシャワーヘッド', 'ポータブルヒートシーラー', '高見えレザードアポケット', '3D足臭リセットブラシ', 'UV歯ブラシ除菌器']
print(f'いまの新しい広告の1人呼ぶ値段: {X:.0f}円')
print('商品｜1個の粗利｜来た100人あたりの個数｜残る粗利（通算）｜最初の14日: 1人呼ぶ値段・残る粗利・倍率｜いまの値段で当てはめた倍率（残る粗利は通算）')
out = []
for n in NAMES:
    r = rows[n]; a, f = r['all'], r['f14']
    unit = a['gp'] / a['q']; per100 = a['q'] / a['k'] * 100
    print(f"  {n}｜{unit:,.0f}円｜{per100:.1f}個｜{a['gpc']:.0f}円｜{f['cpc']:.0f}円・{f['gpc']:.0f}円・{f['m']:.2f}｜{a['gpc']/X:.2f}")
    out.append((n, unit, per100, a['gpc'], f['cpc']))
import statistics as st
print(f"\n1個の粗利 と 残る粗利 の相関: {st.correlation([o[1] for o in out], [o[3] for o in out]):+.2f}／100人あたりの個数 と 残る粗利: {st.correlation([o[2] for o in out], [o[3] for o in out]):+.2f}")
print(f"最初の14日の1人呼ぶ値段: 最小 {min(o[4] for o in out):.0f}円・中央値 {st.median(o[4] for o in out):.0f}円・最大 {max(o[4] for o in out):.0f}円 ↔ いまの新しい広告 {X:.0f}円")
