# 12/17 21:45 ユーザー「うーん、悪いよね今日は。割り切るか」: 今日の通しと夕方を来訪×3% の幅で見る
import json, math
d = json.load(open('shop_h2145_raw.json'))['data']
H = {int(r['hour_of_day']): r for r in d['h']['tableData']['rows']}
O = {int(r['hour_of_day']): r for r in d['o']['tableData']['rows']}
def pois_le(k, m):
    return sum(math.exp(-m) * m**i / math.factorial(i) for i in range(k + 1))
out = []
def block(name, hrs):
    s = sum(int(H[h]['sessions']) for h in hrs if h in H)
    c = sum(int(H[h]['sessions_with_cart_additions']) for h in hrs if h in H)
    ck = sum(int(H[h]['sessions_that_reached_checkout']) for h in hrs if h in H)
    o = sum(int(O[h]['orders']) for h in hrs if h in O)
    g = sum(int(O[h]['gross_sales']) + int(O[h]['discounts']) for h in hrs if h in O)
    m = s * 0.03
    lo, hi = max(0, round(m - 2 * math.sqrt(m))), round(m + 2 * math.sqrt(m))
    out.append(f"{name}: 来訪 {s}・カート {c}（{c/s:.1%}）・決済画面 {ck}・注文 {o}・売上（値引後）{g:,}｜来訪×3% ＝ {m:.1f}（幅 {lo}〜{hi}）・この数以下 {pois_le(o, m):.1%}")
block('0時〜21:45', range(0, 22))
block('0〜15時台', range(0, 16))
block('16時〜21:45', range(16, 22))
block('20時台', [20])
c = d['c']['nodes']
out.append('18:30 以降の注文の払い方: ' + ' / '.join(n['createdAt'] + ' ' + ','.join(n['paymentGatewayNames']) for n in reversed(c)))
open('today_h2145.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
