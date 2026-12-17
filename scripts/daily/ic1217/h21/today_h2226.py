# 12/17 22:26 ユーザー「cvrを劇的に改善させたい。今日もたまたまの範囲か。metaはなんで買う層を連れてこないんだ」
import json, math
d = json.load(open('shop_h2226_raw.json'))['data']
H = d['h']['tableData']['rows']; O = d['o']['tableData']['rows']
s = sum(int(r['sessions']) for r in H); c = sum(int(r['sessions_with_cart_additions']) for r in H)
done = sum(int(r['sessions_that_completed_checkout']) for r in H); o = sum(int(r['orders']) for r in O)
m = s * 0.03
def pois_le(k, mu): return sum(math.exp(-mu) * mu**i / math.factorial(i) for i in range(k + 1))
out = [f"今日 0時〜22:26: 来訪 {s}・カート {c}（{c/s:.2%}）・買った来訪 {done}（{done/s:.2%}）・注文 {o}｜来訪×3% ＝ {m:.1f}（幅 {round(m-2*math.sqrt(m))}〜{round(m+2*math.sqrt(m))}）・この数以下 {pois_le(o, m):.1%}"]
D = d['d']['tableData']['rows']
rates = [(r['day'], int(r['sessions_that_completed_checkout']) / int(r['sessions']), int(r['sessions_with_cart_additions']) / int(r['sessions'])) for r in D]
lo_c = sum(1 for _, x, _ in rates if x < done / s); lo_k = sum(1 for _, _, k in rates if k < c / s)
out.append(f"過去21日（11/26〜12/16・0〜22時台）: 買った来訪の割合 {min(x for _,x,_ in rates):.2%}〜{max(x for _,x,_ in rates):.2%}・今日より低い日 {lo_c}/21｜カートに入れる割合 {min(k for *_,k in rates):.2%}〜{max(k for *_,k in rates):.2%}・今日より低い日 {lo_k}/21")
out.append('広告から来た人（utm_medium=paid）の週ごとの 買った来訪の割合・カートに入れる割合:')
for r in d['p']['tableData']['rows']:
    ss = int(r['sessions']); out.append(f"  {r['week']}〜: 来訪 {ss}・カート {int(r['sessions_with_cart_additions'])/ss:.2%}・買った {int(r['sessions_that_completed_checkout'])/ss:.2%}")
open('today_h2226.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
