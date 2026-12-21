# 12/21 11時 ユーザー「今時点の話だよ」（平日の今日の買う割合が弱いと感じる）
# 0〜10時台どうしで 11/30〜12/20 と今日（月曜）を並べる。Shopify の来訪・カート・決済・注文
import json, math, datetime
J = json.load(open('shop_h10_1221_raw.json'))['data']
S = {r['day']: r for r in J['s']['tableData']['rows']}
O = {r['day']: r for r in J['o']['tableData']['rows']}
WD = '月火水木金土日'
rows = []
for d in sorted(S):
    s, o = S[d], O[d]
    v, ca, ch, cp = (int(s[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout'))
    n = int(o['orders'])
    w = WD[datetime.date.fromisoformat(d).weekday()]
    rows.append(dict(d=d, w=w, v=v, ca=ca, ch=ch, cp=cp, n=n, sales=int(o['gross_sales']) + int(o['discounts'])))
T = rows[-1]; P = rows[:-1]
WK = [r for r in P if r['w'] in '月火水木金']
out = ['12/21（月）0〜10時台（11:0x の取得）↔ 11/30〜12/20 の同じ時刻', '']
out.append('日付 曜 | 来訪 | カート | カート% | 決済画面 | 注文 | 注文/来訪 | 来訪×3%')
for r in rows:
    out.append(f"{r['d'][5:]} {r['w']} | {r['v']} | {r['ca']} | {r['ca']/r['v']:.1%} | {r['ch']} | {r['n']} | {r['n']/r['v']:.2%} | {r['v']*0.03:.1f}")
def pos(key, f, base, label):
    vals = [f(r) for r in base]; t = f(T)
    lo = sum(1 for x in vals if x < t); md = sorted(vals)[len(vals)//2]
    return f"  {label}: 今日 {t:.2%}｜今日より低い日 {lo}/{len(vals)}｜真ん中 {md:.2%}｜{min(vals):.2%}〜{max(vals):.2%}"
for name, base in (('全部の日', P), ('平日だけ', WK)):
    out += ['', f'■ {name}（{len(base)}日）']
    out.append(pos('cart', lambda r: r['ca']/r['v'], base, 'カートに入れる割合'))
    out.append(pos('ord', lambda r: r['n']/r['v'], base, '注文/来訪'))
    out.append(pos('chk', lambda r: r['cp']/r['ch'] if r['ch'] else 0, base, '決済画面→完了'))
    pv = sum(r['v'] for r in base); pc = sum(r['ca'] for r in base); po = sum(r['n'] for r in base)
    for lab, p, k in (('注文', po/pv, T['n']), ('カート', pc/pv, T['ca'])):
        lam = T['v'] * p
        cdf = sum(math.exp(-lam) * lam**x / math.factorial(x) for x in range(k + 1))
        out.append(f"  {lab}の見込み（{name}の割合 {p:.2%} × 来訪 {T['v']}）{lam:.1f} → 今日 {k}・この数以下 {cdf:.0%}")
    vs = sorted(r['v'] for r in base)
    out.append(f"  来訪: 今日 {T['v']}｜真ん中 {vs[len(vs)//2]}｜{vs[0]}〜{vs[-1]}（今日より少ない日 {sum(1 for x in vs if x < T['v'])}/{len(vs)}）")
# 時間ごと（今日）
out += ['', '■ 今日の時間ごと（来訪・カート・決済画面・完了）']
for r in J['h']['tableData']['rows']:
    out.append(f"  {int(r['hour_of_day']):2d}時台 来訪 {r['sessions']}・カート {r['sessions_with_cart_additions']}・決済画面 {r['sessions_that_reached_checkout']}・完了 {r['sessions_that_completed_checkout']}")
# 着いたページ（今日）と 12/01〜12/19 の 0〜10時台の割合からの見込み
B = {r['landing_page_path']: r for r in J['lpw']['tableData']['rows']}
out += ['', '■ 着いたページ（今日 0〜10時台・来訪 20以上）↔ 12/01〜12/19 の 0〜10時台のそのページの割合からの見込み']
ec = tc = 0
for r in J['lp']['tableData']['rows']:
    p = r['landing_page_path']; v = int(r['sessions']); c = int(r['sessions_with_cart_additions'])
    if v < 20: continue
    b = B.get(p)
    if not b: out.append(f"  {p[:60]} 来訪 {v}・カート {c}（比べる元なし）"); continue
    br = int(b['sessions_with_cart_additions']) / int(b['sessions']); e = v * br; ec += e; tc += c
    out.append(f"  {p[10:60]} 来訪 {v}・カート {c}｜見込み {e:.1f}（元 {br:.1%}・元の来訪 {b['sessions']}）")
out.append(f"  合計（来訪 20以上のページ）カート {tc} ↔ 見込み {ec:.1f}")
open('today_h10_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
