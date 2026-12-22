# -*- coding: utf-8 -*-
"""12/22 昼 ユーザー「なんで注文へってきたのかな。伸縮ガラスクリーナーは。徹底的に分析してみそ」
注文の数そのものを分ける。広告の印つきの注文 ＝ 広告費 ×（1円で見せた回数＝見せる値段の逆）×（見た人が押す割合）×（押した1人あたりの注文）。
4つの要素に分けた「減った件数」は対数平均（LMDI）で割り振る＝足すと差にぴったり合う。印の無い注文・カタログ全部（テスト）・別の広告からの注文は別の行にする。
データ: data/daily/daily_ad_video.csv（広告）・shop_glass_day_raw.json（Shopify・日×印）。広告費は 12/21 だけ 12/22 12時台の取り直し。"""
import csv, json, math, datetime, collections, statistics as st
R = '/home/user/LOOana/'
CID = '52565416390612'; CAT = '6966272711008'
ad = collections.defaultdict(lambda: [0.0, 0, 0, 0])            # day -> cost imp clk v3
aset = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0, 0, 0]))
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['campaign'] == '伸縮ガラスクリーナー':
        v = (float(r['cost'] or 0), int(float(r['imp'] or 0)), int(float(r['link_clicks'] or 0)), int(float(r['video_3s'] or 0)))
        for i, x in enumerate(v):
            ad[r['date']][i] += x; aset[r['adset']][r['date']][i] += x
od = collections.defaultdict(lambda: collections.Counter()); un = collections.defaultdict(lambda: collections.Counter()); yen = collections.Counter()
for r in json.load(open('shop_glass_day_raw.json'))['data']['gd']['tableData']['rows']:
    c = r['order_utm_campaign']; k = 'ad' if c == CID else 'none' if c is None else 'cat' if c == CAT else 'other'
    od[r['day']][k] += int(r['orders']); un[r['day']][k] += int(r['net_items_sold']); yen[r['day']] += float(r['gross_sales']) + float(r['discounts'])
D = lambda a, b: [(datetime.date.fromisoformat(a) + datetime.timedelta(i)).isoformat() for i in range((datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days + 1)]
def S(a, b):
    ds = D(a, b); n = len(ds)
    c, i, k, v = (sum(ad[d][j] for d in ds) for j in range(4))
    o = {x: sum(od[d][x] for d in ds) for x in ('ad', 'none', 'cat', 'other')}; u = sum(sum(un[d].values()) for d in ds); y = sum(yen[d] for d in ds)
    return dict(n=n, c=c / n * 7, i=i / n * 7, k=k / n * 7, v=v, **{('o_' + x): o[x] / n * 7 for x in o}, tot=sum(o.values()) / n * 7, raw=sum(o.values()), u=u / n * 7, y=y / n * 7, gp=(y - 988 * u) / n * 7)
L = lambda a, b: a if a == b else (a - b) / math.log(a / b)
out = []; O = out.append
O('# 伸縮ガラスクリーナーの注文の数を分ける（1週間＝7日あたりに直した数字）')
O('■ 週ごと: 注文（この広告の印つき｜印なし｜カタログ｜ほか）｜個数｜広告費/日｜1,000回見せる値段｜押す人/1,000回｜1人呼ぶ値段｜押した100人の注文｜倍率｜利益/日')
w = datetime.date(2026, 9, 7)
while w <= datetime.date(2026, 12, 14):
    a, b = w.isoformat(), (w + datetime.timedelta(6)).isoformat(); s = S(a, b)
    O(f"  {a[5:]}〜: {s['tot']:.0f}（{s['o_ad']:.0f}｜{s['o_none']:.0f}｜{s['o_cat']:.0f}｜{s['o_other']:.0f}）｜{s['u']:.0f}｜{s['c']/7:,.0f}｜{s['c']/s['i']*1000:,.0f}円｜{s['k']/s['i']*1000:.1f}人｜{s['c']/s['k']:.0f}円｜{s['o_ad']/s['k']*100:.2f}件｜{s['gp']/s['c']:.2f}｜{(s['gp']-s['c'])/7:+,.0f}")
    w += datetime.timedelta(7)
s = S('2026-12-21', '2026-12-21'); O(f"  12-21（1日・実数）: 注文 {s['raw']}｜広告費 {s['c']/7:,.0f}")
def dec(n1, a1, b1, n2, a2, b2):
    p, q = S(a1, b1), S(a2, b2)
    f = lambda s: (s['c'], s['i'] / s['c'], s['k'] / s['i'], s['o_ad'] / s['k'])
    P, Q = f(p), f(q); l = L(q['o_ad'], p['o_ad']); parts = [l * math.log(Q[j] / P[j]) for j in range(4)]
    assert abs(sum(parts) - (q['o_ad'] - p['o_ad'])) < 1e-6
    oth = {x: q['o_' + x] - p['o_' + x] for x in ('none', 'cat', 'other')}
    tot = q['tot'] - p['tot']
    O(f"■ {n1} → {n2}: 週 {p['tot']:.0f}件 → {q['tot']:.0f}件（{tot:+.0f}件・×{q['tot']/p['tot']:.2f}）")
    nm = ('広告費を減らした分', '見せる値段が上がった分', '見た人が押さなくなった分', '来た人の買う割合が変わった分')
    val = (f"{p['c']/7:,.0f} → {q['c']/7:,.0f}円/日", f"1,000回 {p['c']/p['i']*1000:,.0f} → {q['c']/q['i']*1000:,.0f}円", f"1,000回で {p['k']/p['i']*1000:.1f} → {q['k']/q['i']*1000:.1f}人", f"押した100人の注文 {P[3]*100:.2f} → {Q[3]*100:.2f}件")
    for j in range(4): O(f"    {nm[j]}: {parts[j]:+.1f}件（減った分の {parts[j]/tot:.0%}）｜{val[j]}")
    O(f"    広告の印が無い注文: {oth['none']:+.1f}件（{oth['none']/tot:.0%}）｜週 {p['o_none']:.1f} → {q['o_none']:.1f}件")
    O(f"    カタログ全部（テスト）・別の広告から: {oth['cat']+oth['other']:+.1f}件（{(oth['cat']+oth['other'])/tot:.0%}）｜週 {p['o_cat']+p['o_other']:.1f} → {q['o_cat']+q['o_other']:.1f}件")
    O(f"    1人呼ぶ値段 {p['c']/p['k']:.0f} → {q['c']/q['k']:.0f}円・倍率 {p['gp']/p['c']:.2f} → {q['gp']/q['c']:.2f}・利益/日 {(p['gp']-p['c'])/7:+,.0f} → {(q['gp']-q['c'])/7:+,.0f}")
    return p, q, parts, oth
T = {}
T[1] = dec('いちばん売れた3週（9/14〜10/4）', '2026-09-14', '2026-10-04', '10〜11月（10/5〜11/29・8週）', '2026-10-05', '2026-11-29')
T[2] = dec('10〜11月（10/5〜11/29・8週）', '2026-10-05', '2026-11-29', '直近2週（12/8〜12/21）', '2026-12-08', '2026-12-21')
T[3] = dec('11/16〜11/29（2週）', '2026-11-16', '2026-11-29', '直近2週（12/8〜12/21）', '2026-12-08', '2026-12-21')
T[4] = dec('いちばん売れた3週（9/14〜10/4）', '2026-09-14', '2026-10-04', '直近2週（12/8〜12/21）', '2026-12-08', '2026-12-21')
# 予算を下げたら呼ぶ値段は安くなるか（週の中の上下だけで見る）
O('■ 広告費を増減した日に、押す人の数はどう動いたか（10/5〜12/20・同じ週の中の上下だけ・対数の傾き。1.0＝広告費と同じ割合で増減＝呼ぶ値段は変わらない）')
xs = []; ys = []; os_ = []
w = datetime.date(2026, 10, 5)
while w <= datetime.date(2026, 12, 14):
    ds = [d for d in D(w.isoformat(), (w + datetime.timedelta(6)).isoformat()) if d != '2026-12-14']
    lx = [math.log(ad[d][0]) for d in ds]; ly = [math.log(ad[d][2]) for d in ds]
    xs += [x - st.mean(lx) for x in lx]; ys += [y - st.mean(ly) for y in ly]; w += datetime.timedelta(7)
b = sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs); res = [y - b * x for x, y in zip(xs, ys)]
se = math.sqrt(sum(r * r for r in res) / (len(xs) - 11 - 1) / sum(x * x for x in xs))
O(f"  傾き {b:.2f}（±{2*se:.2f}・{len(xs)}日）")
# 広告費の多い週・少ない週の倍率
wk = []
w = datetime.date(2026, 10, 5)
while w <= datetime.date(2026, 12, 14):
    q = S(w.isoformat(), (w + datetime.timedelta(6)).isoformat()); wk.append((w.isoformat()[5:], q['c'] / 7, q['gp'] / q['c'], q['c'] / q['k'])); w += datetime.timedelta(7)
O('  週ごとの 広告費/日・倍率・1人呼ぶ値段: ' + '／'.join(f"{a} {b/1000:.1f}千・{c:.2f}・{e:.0f}円" for a, b, c, e in wk))
# 日予算の変更
B = collections.OrderedDict()
for r in csv.DictReader(open(R + 'data/budget-snapshots.csv', encoding='utf-8')):
    r = list(r.values())
    if r[2].startswith('伸縮ガラスクリーナー') and r[2] != '': B.setdefault(r[0], {})[r[2]] = int(float(r[3]))
cur = {}; line = []; last = None
for t, v in B.items():
    if t < '2026-11-01': cur.update(v); continue
    cur.update(v); s = sum(x for k, x in cur.items())
    if s != last: line.append(f"{t[5:]} {s:,}"); last = s
O('■ 日予算の合計の変わり方（11月から。記録の日付・a などは同じ日の中の変更）: ' + ' → '.join(line))
open('orders_why_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
