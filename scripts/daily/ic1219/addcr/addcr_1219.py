# 12/19 10時 ユーザー「同じ広告セットに追加したやつはどうなってる？」
# 快適マジックインソール v4-2 の広告C（12/18 23:27〜）と、高見えレザードアポケット v2 の広告B（12/18 23:50〜）を、
# 同じ広告セットの元の広告と並べる。今日（12/19）は 0時〜10時ごろの途中の数字
import json, math
M = json.load(open('meta_addcr_1213_1219_raw.json'))['data']['data'].splitlines()[1:]
S = json.load(open('shop_addcr_1213_1219_raw.json'))['data']
rows = []
for l in M:
    p = [x.strip().strip('"') for x in l.split(',')]
    f = lambda x: float(x) if x not in ('', 'null') else 0.0
    rows.append(dict(date=p[0], camp=p[1], adset=p[2], ad=p[3], id=p[4], cost=f(p[5]), imp=f(p[6]), clk=f(p[7]), v3=f(p[8]), cart=f(p[9]), pur=f(p[10])))
odr = {}; ses = {}
for r in S['o']['tableData']['rows']:
    k = (r['day'], r['order_utm_content']); o = odr.setdefault(k, [0, 0, 0.0])
    o[0] += int(r['orders']); o[1] += int(r['net_items_sold']); o[2] += float(r['gross_sales']) + float(r['discounts'])
for r in S['s']['tableData']['rows']:
    k = (r['day'], r['utm_content']); s = ses.setdefault(k, [0, 0, 0, 0])
    for j, c in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): s[j] += int(r[c])
def agg(ad_id, days):
    a = dict(cost=0, imp=0, clk=0, v3=0, cart=0); o = [0, 0, 0.0]; s = [0, 0, 0, 0]
    for r in rows:
        if r['id'] == ad_id and r['date'] in days:
            for k in a: a[k] += r[k]
    for d in days:
        for j, v in enumerate(odr.get((d, ad_id), [0, 0, 0.0])): o[j] += v
        for j, v in enumerate(ses.get((d, ad_id), [0, 0, 0, 0])): s[j] += v
    return a, o, s
def line(lab, a, o, s, tot=None):
    cpc = a['cost'] / a['clk'] if a['clk'] else 0
    sh = f"取り分 {a['cost']/tot:.0%}・" if tot else ''
    lo, hi = (max(a['clk'] - 2 * math.sqrt(a['clk']), 0.5), a['clk'] + 2 * math.sqrt(a['clk'])) if a['clk'] else (0, 0)
    rng = f"（ぶれ {a['cost']/hi:.0f}〜{a['cost']/lo:.0f}円）" if a['clk'] else ''
    return (f"  {lab}: {sh}広告費 {a['cost']:,.0f}・表示 {a['imp']:,.0f}・クリック {a['clk']:.0f}・1人呼ぶ値段 {cpc:.0f}円{rng}"
            f"・クリック率 {a['clk']/a['imp']:.2%}・3秒まで見た {a['v3']/a['imp']:.1%}・見た人が押す {a['clk']/a['v3'] if a['v3'] else 0:.1%}"
            f"・来訪 {s[0]}・カート {s[1]}・決済画面 {s[2]}・購入 {s[3]}｜印つきの注文 {o[0]}件 {o[1]}個 {o[2]:,.0f}円")
out = []
T = '2026-12-19'
for lab, old, new, olddays in (('快適マジックインソール v4-2（日予算 8,000円）', ('広告B', '52592594340212'), ('広告C', '52593663466412'), ['2026-12-13', '2026-12-14', '2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18']),
                                ('高見えレザードアポケット v2（日予算 8,000円）', ('広告A', '52592748447212'), ('広告B', '52593667485212'), ['2026-12-14', '2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18'])):
    out.append(f"■ {lab}")
    a1, o1, s1 = agg(old[1], [T]); a2, o2, s2 = agg(new[1], [T]); tot = a1['cost'] + a2['cost']
    out.append(f" 今日 12/19（途中）")
    out.append(line(f"{new[0]}（足した）", a2, o2, s2, tot))
    out.append(line(f"{old[0]}（元）", a1, o1, s1, tot))
    a0, o0, s0 = agg(old[1], olddays)
    out.append(f" 比べる元＝{old[0]} の {olddays[0][5:]}〜{olddays[-1][5:]}（足す前）")
    out.append(line(old[0], a0, o0, s0))
    exp = a2['imp'] * a0['clk'] / a0['imp']
    out.append(f"  {new[0]} が元のクリック率なら {exp:.1f}クリック → 実際 {a2['clk']:.0f}（クリックが少なく、偶然の範囲かどうかを言える量ではない）")
open('addcr_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
