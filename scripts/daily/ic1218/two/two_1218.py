# -*- coding: utf-8 -*-
"""12/18 夕方 ユーザー「ナノガラスとガラスクリーナーに問題がある。ここ数日どっちもうまくいってない。成功させるには」
ナノガラス脱毛パッドと伸縮ガラスクリーナーを 広告ごと・入口ごと・時間帯ごと・年代/配信面ごと に分ける。
12/18 は途中（17時ごろまで）。"""
import json, re, collections, math
out = []
def P(s=''): out.append(s)
S = json.load(open('shop_nano_ads_raw.json')); S = S.get('data', S)
H = json.load(open('shop_two_hourly_raw.json'))['data']
src = open('/home/user/LOOana/scripts/product_tabs.py', encoding='utf-8').read()
g = {}; exec(src[src.index('COST = {'):src.index('PRICE = {')], g); COST = g['COST']
CN, CG = COST['ナノガラス脱毛パッド'], COST['伸縮ガラスクリーナー']
A, W = '6982375685008', '52591064841012'
def I(x): return int(float(x or 0))
def tail(k, mu):
    return sum(math.exp(-mu) * mu**i / math.factorial(i) for i in range(int(k) + 1))

# ---------- ナノ: 広告ごと ----------
P('■ ナノガラス脱毛パッド 広告ごと（来訪の印）: 来訪｜カート（割合）｜購入（来た100人あたり）')
def agg(rows, key, val, d0, d1):
    s = c = p = 0
    for r in rows:
        if r[key] == val and d0 <= r['day'] <= d1:
            s += I(r['sessions']); c += I(r['sessions_with_cart_additions']); p += I(r['sessions_that_completed_checkout'])
    return s, c, p
nu = S['nu']['tableData']['rows']
for nm, idv, b0 in (('今の広告A', A, '2026-11-27'), ('冬テスト', W, '2026-12-06')):
    b = agg(nu, 'utm_content', idv, b0, '2026-12-15'); a = agg(nu, 'utm_content', idv, '2026-12-16', '2026-12-18')
    P(f"{nm}｜{b0[5:]}〜12/15: {b[0]}｜{b[1]}（{b[1]/b[0]:.1%}）｜{b[2]}（{b[2]/b[0]*100:.2f}）｜12/16〜12/18: {a[0]}｜{a[1]}（{a[1]/a[0]:.1%}・見込み {a[0]*b[1]/b[0]:.1f}・この数以下 {tail(a[1], a[0]*b[1]/b[0]):.2%}）｜{a[2]}（{a[2]/a[0]*100:.2f}・見込み {a[0]*b[2]/b[0]:.1f}・この数以下 {tail(a[2], a[0]*b[2]/b[0]):.1%}）")
for d in ('2026-12-13','2026-12-14','2026-12-15','2026-12-16','2026-12-17','2026-12-18'):
    x = agg(nu,'utm_content',A,d,d); y = agg(nu,'utm_content',W,d,d)
    P(f"  {d[5:]}｜A {x[0]}・{x[1]}・{x[2]}｜冬テスト {y[0]}・{y[1]}・{y[2]}")

# ---------- ナノ: 入口ごと ----------
P(); P('■ ナノガラス脱毛パッドのページ 入口ごと: 来訪｜カート（割合）｜購入')
nr = S['nref']['tableData']['rows']
for nm, val in (('Instagram', 'instagram'), ('参照元なし', None), ('Facebook', 'facebook')):
    b = agg(nr, 'referrer_name', val, '2026-12-04', '2026-12-15'); a = agg(nr, 'referrer_name', val, '2026-12-16', '2026-12-18')
    P(f"{nm}｜12/04〜12/15: {b[0]}｜{b[1]}（{b[1]/b[0]:.1%}）｜{b[2]}｜12/16〜12/18: {a[0]}｜{a[1]}（{a[1]/a[0]:.1%}・見込み {a[0]*b[1]/b[0]:.1f}・この数以下 {tail(a[1], a[0]*b[1]/b[0]):.2%}）｜{a[2]}（見込み {a[0]*b[2]/b[0]:.1f}）")

# ---------- 時間帯ごと ----------
BL = (('0〜11時台', 0, 11), ('12〜17時台', 12, 17), ('18〜23時台', 18, 23))
def hagg(rows, d0, d1, h0, h1):
    s = c = p = 0
    for r in rows:
        if d0 <= r['day'] <= d1 and h0 <= I(r['hour_of_day']) <= h1:
            s += I(r['sessions']); c += I(r['sessions_with_cart_additions']); p += I(r['sessions_that_completed_checkout'])
    return s, c, p
for nm, key, base in (('ナノガラス脱毛パッド', 'nh', ('2026-11-27', '2026-12-15')), ('伸縮ガラスクリーナー', 'gh', ('2026-11-27', '2026-12-16'))):
    rows = H[key]['tableData']['rows']
    P(); P(f'■ {nm}のページ 時間帯ごと: 来訪｜カート（割合）｜購入　基準 {base[0][5:]}〜{base[1][5:]}')
    for bn, h0, h1 in BL:
        b = hagg(rows, base[0], base[1], h0, h1)
        line = f"{bn}｜基準 {b[0]}｜{b[1]}（{b[1]/b[0]:.1%}）｜{b[2]}（{b[2]/b[0]:.2%}）"
        for d in ('2026-12-16', '2026-12-17', '2026-12-18'):
            a = hagg(rows, d, d, h0, h1)
            if a[0]: line += f"｜{d[5:]} {a[0]}・{a[1]}（{a[1]/a[0]:.1%}・見込み {a[0]*b[1]/b[0]:.1f}）・{a[2]}"
        P(line)
    # 3日まとめ（ナノ）/ 12/17〜18（ガラス）
    d0 = '2026-12-16' if key == 'nh' else '2026-12-17'
    for bn, h0, h1 in BL:
        b = hagg(rows, base[0], base[1], h0, h1); a = hagg(rows, d0, '2026-12-18', h0, h1)
        P(f"  {d0[5:]}〜12/18 {bn}: 来訪 {a[0]}・カート {a[1]}（見込み {a[0]*b[1]/b[0]:.1f}・この数以下 {tail(a[1], a[0]*b[1]/b[0]):.2%}）・購入 {a[2]}（見込み {a[0]*b[2]/b[0]:.1f}・この数以下 {tail(a[2], a[0]*b[2]/b[0]):.1%}）")
    # 12〜17時台のカート0が続いた来訪の長さ（日ごと）
    line = '  12〜17時台 日ごとのカート: '
    for d in sorted({r['day'] for r in rows}):
        a = hagg(rows, d, d, 12, 17)
        if d >= '2026-12-08': line += f"{d[8:]}日 {a[1]}/{a[0]}  "
    P(line)

# ---------- Meta 時間帯（広告セットごと） ----------
M = json.load(open('meta_two_hourly_1209_1218_raw.json'))['data']['data'].splitlines()[1:]
mh = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
for l in M:
    mm = re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):[^"]*",(.*),([^,]*),([^,]*),([^,]*),([^,]*),([^,]*)$', l)
    if not mm: continue
    d, h, ad = mm.group(1), int(mm.group(2)), mm.group(3)
    v = [0 if x in ('null', '') else float(x) for x in mm.groups()[3:]]
    for i in range(5): mh[(ad, d, h)][i] += v[i]
def magg(ad, d0, d1, h0, h1):
    t = [0]*5
    for (a, d, h), v in mh.items():
        if a == ad and d0 <= d <= d1 and h0 <= h <= h1:
            for i in range(5): t[i] += v[i]
    return t
P(); P('■ Meta 時間帯ごと（広告セット）: 広告費｜クリック｜1人呼ぶ値段｜1,000回見せる値段｜クリック率｜カート÷クリック')
for ad in ('ナノガラス脱毛パッド２', 'ナノガラス脱毛パッド２冬テスト', '伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'):
    P(f'［{ad}］')
    for bn, h0, h1 in BL:
        line = bn
        for lab, d0, d1 in (('12/09〜12/15', '2026-12-09', '2026-12-15'), ('12/16', '2026-12-16', '2026-12-16'), ('12/17', '2026-12-17', '2026-12-17'), ('12/18', '2026-12-18', '2026-12-18')):
            t = magg(ad, d0, d1, h0, h1)
            if t[2]: line += f"｜{lab}: {t[0]:,.0f}円・{t[2]:.0f}・{t[0]/t[2]:.0f}円・{t[0]/t[1]*1000:,.0f}円・{t[2]/t[1]:.2%}・{t[3]/t[2]:.1%}"
        P(line)

# ---------- 広告セットごとの利益（印つき） ----------
P(); P('■ 広告セットごとの利益（印つきの注文・原価は商品の平均）: 広告費｜注文｜売上（値引後）｜粗利｜倍率｜利益')
ns = S['ns']['tableData']['rows']
G = json.load(open('../h16/shop_glass_raw.json'))['data']['gsales']['tableData']['rows']
def sal(rows, ids, d0, d1, key='order_utm_content'):
    o = s = q = 0
    for r in rows:
        if r[key] in ids and d0 <= r['day'] <= d1:
            o += I(r['orders']); s += I(r['gross_sales']) + I(r['discounts']); q += I(r['net_items_sold'])
    return o, s, q
def cost(ad, d0, d1): return magg(ad, d0, d1, 0, 23)[0]
SETS = (('ナノガラス脱毛パッド２', ns, {A}, CN), ('ナノガラス脱毛パッド２冬テスト', ns, {W}, CN),
        ('伸縮ガラスクリーナー', G, {'52565416390412', '52590122221812'}, CG), ('伸縮ガラスクリーナー sabu', G, {'52574893796212'}, CG))
for ad, rows, ids, cu in SETS:
    line = ad
    for lab, d0, d1 in (('12/09〜12/15', '2026-12-09', '2026-12-15'), ('12/16〜12/17', '2026-12-16', '2026-12-17'), ('12/11〜12/17（7日）', '2026-12-11', '2026-12-17')):
        o, s, q = sal(rows, ids, d0, d1); c = cost(ad, d0, d1); gp = s - q*cu
        line += f"｜{lab}: {c:,.0f}・{o}・{s:,}・{gp:,.0f}・{gp/c:.2f}・{gp-c:+,.0f}"
    P(line)
P(f'（原価: ナノガラス脱毛パッド {CN}円・伸縮ガラスクリーナー {CG}円。印の無い注文・カタログ経由は入っていない。12/17 の広告費は 12/18 夕方の取得）')

# ---------- Meta 年代・配信面: 同じ区分の中で落ちたか（ナノ２） ----------
def load(fn):
    L = json.load(open(fn))['data']['data'].splitlines()
    hd = L[0][L[0].index('{')+1:L[0].index('}')].split(',')
    rows = []
    for l in L[1:]:
        import csv, io
        v = next(csv.reader(io.StringIO(l.strip())))
        rows.append(dict(zip(hd, v)))
    return rows
def f(x): return 0 if x in ('null', '', None) else float(x)
for title, fn, keyf in (('年代', '../h16/meta_nn_agegender_1204_1218_raw.json', lambda r: '18〜34歳' if r['age'] in ('18-24', '25-34') else ('35〜44歳' if r['age'] == '35-44' else '45歳以上')),
                        ('配信面', '../h16/meta_nn_placement_1204_1218_raw.json', lambda r: ('リール' if 'reels' in r['platform_position'].lower() else ('フィード' if 'feed' in r['platform_position'].lower() else 'そのほか')))):
    rows = load(fn)
    P(); P(f'■ ナノガラス脱毛パッド２ {title}ごと（Meta 計上）: クリック｜1人呼ぶ値段｜カート÷クリック｜購入÷クリック')
    for per, d0, d1 in (('12/04〜12/15', '2026-12-04', '2026-12-15'), ('12/16〜12/18', '2026-12-16', '2026-12-18')):
        t = collections.defaultdict(lambda: [0, 0, 0, 0])
        for r in rows:
            if r['adset_name'] != 'ナノガラス脱毛パッド２' or not (d0 <= r['date'] <= d1): continue
            k = keyf(r); t[k][0] += f(r['cost']); t[k][1] += f(r['link_clicks']); t[k][2] += f(r['offsite_conversions_fb_pixel_add_to_cart']); t[k][3] += f(r['offsite_conversions_fb_pixel_purchase'])
        P(per + ': ' + '／'.join(f"{k} {v[1]:.0f}・{v[0]/v[1]:.0f}円・{v[2]/v[1]:.1%}・{v[3]/v[1]:.2%}" for k, v in sorted(t.items()) if v[1]))
open('two_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
