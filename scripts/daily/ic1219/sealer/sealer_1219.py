# 12/19 11時台 ユーザー「ヒートシーラーどうする？」
# ポータブルヒートシーラー v3（キャンペーン 52593388009812・12/17 16:35〜・8,000円/日・売価 4,480・原価 1,119）
# 数字は 11:2x の取得（Meta キャンペーン×日・Shopify の商品×日×utm・このキャンペーンの来訪）を写したもの
import math
COST, PRICE, BUD = 1119, 4480, 8000
meta = {'12-17': (2804, 391, 10), '12-18': (8734, 862, 35), '12-19': (3965, 335, 10)}
spend = sum(v[0] for v in meta.values()); imp = sum(v[1] for v in meta.values()); clk = sum(v[2] for v in meta.values())
# 印つき（この広告）: 12/18 1注文2個 8,960−896・12/19 1注文1個 4,480 ／ 自動メール: 12/18 1注文2個 8,960−896
tag_sales, tag_units, tag_orders = 8960 - 896 + 4480, 3, 2
all_sales, all_units, all_orders = tag_sales + 8960 - 896, 5, 3
visits = 9 + 33 + 10
out = []
P = out.append
P(f"出してから（12/17 16:35〜12/19 11:2x）: 広告費 {spend:,}・表示 {imp:,}・{clk}クリック・1,000回 {spend/imp*1000:,.0f}円・クリック率 {clk/imp:.2%}・1人呼ぶ値段 {spend/clk:.0f}円")
for lab, s, u, o in (('この広告から来た注文だけ', tag_sales, tag_units, tag_orders), ('商品の全注文（自動メールの2個を含む）', all_sales, all_units, all_orders)):
    gm = s - u * COST
    P(f"  {lab}: {o}注文{u}個・売上 {s:,}・粗利 {gm:,}・倍率 {gm/spend:.2f}・利益 {gm-spend:+,}・広告費1万円あたり {u/spend*1e4:.1f}個")
P(f"  来訪 {visits}（カート 3・購入 2）・来た100人の注文 {tag_orders/visits*100:.1f}件・来た1人から残る粗利 {(tag_sales-tag_units*COST)/visits:.0f}円")
# 7日（12/17〜12/23）で 1.25 に届くか
rest = BUD - meta['12-19'][0] + BUD * 4
tot = spend + rest
gm_now = all_sales - all_units * COST
need_gm = 1.25 * tot - gm_now
gm_unit = (all_sales - all_units * COST) / all_units
need_units = math.ceil(need_gm / gm_unit)
P(f"7日（12/17〜12/23）: 残りの広告費 約{rest:,}・合計 約{tot:,} → 1.25 に要る粗利 {1.25*tot:,.0f}・今 {gm_now:,} → あと約{need_units}個（1個の粗利 {gm_unit:,.0f}）")
def pge(k, lam):
    return 1 - sum(math.exp(-lam) * lam**i / math.factorial(i) for i in range(k))
for lab, rate in (('今の全注文の売れ方', all_units / spend), ('この広告から来た注文の売れ方', tag_units / spend), ('v1（3,980円の頃）の売れ方 広告費1万円あたり', 198 / 367849)):
    lam = rate * rest
    P(f"  {lab}（1万円あたり {rate*1e4:.1f}個）: 残りの見込み {lam:.1f}個 → {need_units}個以上は {pge(need_units, lam):.0%}（個数で数えた目安。まとめ買いで個数は固まって増える）")
# 赤字にならない1人呼ぶ値段
for lab, g in (('今の買われ方（来た1人 177円）', (tag_sales - tag_units*COST)/visits), ('v1 の買われ方（来た100人 3.74個 × 粗利 3,361）', 0.0374*(PRICE-COST))):
    P(f"  1人呼ぶ値段の線〔{lab}〕: 1.0 → {g:.0f}円・1.25 → {g/1.25:.0f}円・1.5 → {g/1.5:.0f}円（今 {spend/clk:.0f}円）")
# 続けた場合の残りの損得（目安）
for r in (0.6, 0.97, 1.25):
    P(f"  残り {rest:,}円を倍率 {r} で使ったときの利益 {rest*(r-1):+,.0f}円")
open('sealer_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
