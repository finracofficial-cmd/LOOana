# -*- coding: utf-8 -*-
"""12/17 21時 ユーザー「セット購入を増やすには？」: 個数÷注文の流れと商品別（11/17〜12/16）を 10/22〜11/20（ic1121/aov）と比べる"""
import json, re
R = json.load(open('bundle_1117_1216_raw.json'))['data']
def rows(k): return R[k]['tableData']['rows']
def short(t):
    t = re.sub(r'【[^】]*】', '', t or ''); return t.replace('LOOTY', '').strip()
out = []
out.append('■ 週ごと（LOOTY の商品の行だけ・VIP特典と優先配送を除く）: 注文・個数・個数÷注文・値引き÷売上')
for r in rows('w'):
    o, q, g, d = int(r['orders']), int(r['quantity_ordered']), int(r['gross_sales']), -int(r['discounts'])
    out.append(f"  {r['week']}〜  注文 {o}・個数 {q}・{q/o:.2f}・値引き {d/g:.1%}" + ('（12/14〜16 の3日）' if r['week']=='2026-12-14' else ''))
OLD = {'高見えレザーヘッドレストフック':1.89,'快適マジックインソール':1.51,'コードレスダブルミスト加湿器':1.46,'クリアビューレインガードフィルム':1.40,
       '姿勢サポートチェア':1.38,'伸縮ワックス洗車ブラシ':1.24,'ポータブルヒートシーラー':1.27,'伸縮ガラスクリーナー':1.26,'ワイド水切りワイパー':1.16,
       'W固定スマホ車載ホルダー':1.16,'マグネットドアクッション':1.13,'360°マルチクリップ車載スマホホルダー':1.10,'ナノガラス脱毛パッド':1.10,
       '4-in-1マルチクリーナー':1.10,'スマートノーズEMS美顔器':1.00}
out.append('')
out.append('■ 商品別（11/17〜12/16・注文20件以上）: 注文・個数÷注文・2個目以降の個数の割合（=(個数−注文)÷注文）・値引き÷売上｜10/22〜11/20 の個数÷注文')
P = [r for r in rows('p') if r['product_title'] and 'LOOTY' in r['product_title'] and int(r['orders']) >= 20]
P.sort(key=lambda r: -int(r['quantity_ordered'])/int(r['orders']))
for r in P:
    n = short(r['product_title']); o, q, g, d = int(r['orders']), int(r['quantity_ordered']), int(r['gross_sales']), -int(r['discounts'])
    out.append(f"  {n}: 注文 {o}・{q/o:.2f}・{(q-o)/o:.0%}・値引き {d/g:.1%}｜前 {OLD.get(n,'—')}")
T = rows('t')[0]; o, q = int(T['orders']), int(T['quantity_ordered'])
L = [r for r in rows('p') if r['product_title'] and 'LOOTY' in r['product_title']]
lo, lq = sum(int(r['orders']) for r in L), sum(int(r['quantity_ordered']) for r in L)
vip = sum(int(r['orders']) for r in rows('p') if r['product_title'] and r['product_title'].startswith('VIP特典'))
out.append('')
out.append(f"■ 30日の全体: 注文 {o}・商品の行（注文×商品）{lo}・LOOTY の商品の個数 {lq}・商品の行÷注文 {lo/o:.3f}（1を超えた分 ≒ 別の商品を一緒に買った注文の目安）・VIP特典の行 {vip}（7,000円以上の注文の目安 {vip/o:.1%}）")
open('bundle_1217.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
