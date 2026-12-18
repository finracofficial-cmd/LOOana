# 12/18 22時台 ユーザー「ナノガラスはなんでこんなパフォーマンス落ち始めた？今が悪いのか良いのか」
# 商品ページ（washable-reusable-fuzz-remover）に着いた来訪の 日ごと・3日ずつ と、伸縮ガラスクリーナーの今日
import json, math
D = json.load(open('shop_nano_glass_2218_raw.json'))['data']
rows = D['dl']['tableData']['rows']
def pois_le(k, lam):
    return sum(math.exp(-lam) * lam**i / math.factorial(i) for i in range(k + 1))
out = ['■ ナノガラス脱毛パッドのページ（日ごと・12/18 は 22時台までの途中）']
for r in rows:
    s, c, ch, p = (int(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout'))
    out.append(f"  {r['day']} 来訪 {s}・カート {c}（{c/s:.1%}）・決済画面 {ch}・購入 {p}（{p/s:.2%}）")
base = [r for r in rows if r['day'] <= '2026-12-15']; now = [r for r in rows if r['day'] >= '2026-12-16']
def tot(rs, k): return sum(int(r[k]) for r in rs)
bs, bc, bp = tot(base, 'sessions'), tot(base, 'sessions_with_cart_additions'), tot(base, 'sessions_that_completed_checkout')
ns, nc, np_ = tot(now, 'sessions'), tot(now, 'sessions_with_cart_additions'), tot(now, 'sessions_that_completed_checkout')
ec, ep = ns * bc / bs, ns * bp / bs
out.append(f"  12/01〜12/15: 来訪 {bs}（1日 {bs/15:.0f}）・カート {bc/bs:.2%}・購入 {bp/bs:.2%}")
out.append(f"  12/16〜12/18: 来訪 {ns}（1日 {ns/3:.0f}）・カート {nc}（{nc/ns:.2%}｜見込み {ec:.1f}・この数以下 {pois_le(nc, ec):.2%}）・購入 {np_}（{np_/ns:.2%}｜見込み {ep:.1f}・この数以下 {pois_le(np_, ep):.2%}）")
w = []
for i in range(len(base) - 2):
    s = sum(int(base[i + j]['sessions']) for j in range(3)); c = sum(int(base[i + j]['sessions_with_cart_additions']) for j in range(3))
    w.append((c / s, base[i]['day']))
out.append(f"  12/01〜12/15 の3日ずつ（13個）のカートの割合: いちばん低い {min(w)[0]:.2%}（{min(w)[1]}〜）・いちばん高い {max(w)[0]:.2%} → 12/16〜18 の {nc/ns:.2%} はどれより低い")
od = D['od']['tableData']['rows']
out.append('■ ナノガラス脱毛パッドの注文（商品全体・日ごと）: ' + '、'.join(f"{r['day'][5:]} {r['orders']}件{r['net_items_sold']}個" for r in od))
g = D['gl']['tableData']['rows']
gb = [r for r in g if r['day'] <= '2026-12-17']
gs, gc = sum(int(r['sessions']) for r in gb), sum(int(r['sessions_with_cart_additions']) for r in gb)
t = [r for r in g if r['day'] == '2026-12-18'][0]
lam = int(t['sessions']) * gc / gs
out.append(f"■ 伸縮ガラスクリーナーのページ: 12/11〜12/17 カート {gc/gs:.2%}｜12/18（途中）来訪 {t['sessions']}・カート {t['sessions_with_cart_additions']}（見込み {lam:.1f}・この数以下 {pois_le(int(t['sessions_with_cart_additions']), lam):.1%}）・購入 {t['sessions_that_completed_checkout']}")
open('nano_now_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
