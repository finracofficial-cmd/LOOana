# -*- coding: utf-8 -*-
"""12/16 22:30 ユーザー「健康サンダル微妙か？」: 健康サンダルv2（16:31 オン・17時台から配信）のここまで。
数字は保存した取得結果から読む（手で写さない）。途中の数字。"""
import json, math
T = json.load(open('meta_sandal_total_2230_raw.json'))['data']['data'].splitlines()[1].strip().split(',')
f = lambda v: float(v) if v not in ('null', '') else 0.0
cost, imp, clk, lpv, v3, atc, pur = [f(x) for x in T[2:9]]
S = json.load(open('shop_sandal_2230_raw.json'))['data']
rows = [r for r in S['lp']['tableData']['rows'] if r['utm_content'] == '52593187273012']
ses = sum(int(r['sessions']) for r in rows); cart = sum(int(r['sessions_with_cart_additions']) for r in rows)
bounce = sum(int(r['sessions']) * float(r['bounce_rate']) for r in rows)
ext = sum(int(r['sessions']) for r in S['lp']['tableData']['rows'] if r['utm_content'] != '52593187273012')
GP = 4980 - 1162
out = []; P = out.append
P('■ 健康サンダルv2（12/16 16:31 オン〜22:30・途中）')
P(f"広告費 {cost:,.0f}円（事故停止の線 {GP*3:,}円の {cost/(GP*3):.0%}・返事待ちの案の線 {GP*1.5:,.0f}円の {cost/(GP*1.5):.0%}）")
lo, hi = max(clk - 2 * math.sqrt(clk), 1), clk + 2 * math.sqrt(clk)
P(f"表示 {imp:.0f}・クリック {clk:.0f}・1人呼ぶ値段 {cost/clk:.0f}円（クリック数のぶれ ±2σ で {cost/hi:.0f}〜{cost/lo:.0f}円）・クリック率 {clk/imp:.2%}・1,000回見せる値段 {cost/imp*1000:,.0f}円")
P(f"3秒まで見た {v3/imp:.1%}・見た人が押す {clk/v3:.1%}（目安 8%・ぶれ {lo/v3:.1%}〜{hi/v3:.1%}）")
P(f"Meta のカート {atc:.0f}・購入 {pur:.0f}｜Shopify 印つき（広告A）来訪 {ses}・カート {cart}・すぐ帰った {bounce:.0f}/{ses}｜商品の拡張から別ページへ {ext}来訪")
P(f"カート 0 の確率（ふだんの 6% なら）{0.94**ses:.0%}｜購入 0 の確率: 倍率 1.25 の売れ方（広告費1万円あたり {12500/GP:.1f}足）でも {math.exp(-cost*1.25/GP):.0%}・1.94 でも {math.exp(-cost*1.94/GP):.0%}")
P(f"1.25 に要る1人呼ぶ値段: 通算の買われ方（残る粗利 154円）{154/1.25:.0f}円以下・最後の14日（111円）{111/1.25:.0f}円以下")
P('比べ: 新しい広告の最初の14日のふつう 110円（99〜133円）｜前回の健康サンダル 通算 121円・最後の14日 119円｜初日の例 2WAY防眩サンバイザー 80円・車用ヒートシートクッション 98円・ドアサイド収納ボックス 177円・伸縮ワックス洗車ブラシ v2 188円')
open('sandal_h22_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
