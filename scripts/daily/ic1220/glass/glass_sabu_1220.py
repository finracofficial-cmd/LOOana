# 12/20 00時台 ユーザー「ガラスクリーナーはさぶ２つあるやん？それはどうなん？sabu3のパフもどうなん？それによっては止めたり統合したり予算調整しないと」
# 伸縮ガラスクリーナーの広告セット（主・sabu・sabu 3）を週ごと・直近で並べる。数字は data/daily の保存ファイルから読む（12/19 は 12/20 00時台の暫定）
import csv, datetime, collections, pickle
D = '/home/user/LOOana/data/daily/'
pk = pickle.load(open('/tmp/rep1219w.pkl', 'rb'))
C, P = pk['COST']['伸縮ガラスクリーナー'], pk['PRICE']['伸縮ガラスクリーナー']
SET = {'52565416390412': '主', '52590122221812': '主', '52574893796212': 'sabu', '52593676978812': 'sabu 3', '52592441998612': 'sabu2'}
TAG = {'52565416390412': '主', '52590122221812': '主', '52574893796212': 'sabu', '52592442991012': 'sabu2'}
ad = collections.defaultdict(lambda: [0.0] * 5)   # (set, date) -> cost, imp, clk, v3, meta_purch
for r in csv.DictReader(open(D + 'daily_ad_video.csv', encoding='utf-8')):
    if r['ad_id'] in SET:
        a = ad[(SET[r['ad_id']], r['date'])]
        for i, k in enumerate(['cost', 'imp', 'link_clicks', 'video_3s', 'purchases']):
            a[i] += float(r[k] or 0)
od = collections.defaultdict(lambda: [0.0] * 3)   # orders, sales, items
for r in csv.DictReader(open(D + 'daily_utm_content.csv', encoding='utf-8')):
    if r['utm_campaign'] == '52565416390612' and r['utm_content'] in TAG:
        o = od[(TAG[r['utm_content']], r['date'])]
        o[0] += float(r['orders']); o[1] += float(r['gross']) - float(r['disc']); o[2] += float(r['items'])
def win(s, a, b):
    d0 = datetime.date.fromisoformat(a); d1 = datetime.date.fromisoformat(b)
    c = [0.0] * 5; o = [0.0] * 3
    while d0 <= d1:
        k = (s, d0.isoformat())
        c = [x + y for x, y in zip(c, ad[k])]; o = [x + y for x, y in zip(o, od[k])]
        d0 += datetime.timedelta(1)
    cost, imp, clk, v3, mp = c; n, sales, items = o
    gp = sales - items * C
    f = lambda x, y, m=1: (x / y * m) if y else float('nan')
    return dict(cost=cost, clk=clk, cpm=f(cost, imp, 1000), ctr=f(clk, imp, 100), cpc=f(cost, clk), v3=f(v3, imp, 100),
                p3=f(clk, v3, 100), per100=f(n, clk, 100), n=n, items=items, ratio=f(gp, cost), profit=gp - cost, mp=mp)
def row(s, a, b, lab):
    w = win(s, a, b)
    return (f"  {lab:<22}{s:<7} 広告費 {w['cost']:>8,.0f}｜見せる値段 {w['cpm']:>5,.0f}円｜クリック率 {w['ctr']:.2f}%｜1人 {w['cpc']:>4.0f}円"
            f"｜3秒 {w['v3']:.1f}%・押す {w['p3']:.1f}%｜印つき {w['n']:.0f}注文 {w['items']:.0f}個（来た100人 {w['per100']:.2f}件）｜倍率 {w['ratio']:.2f}｜利益 {w['profit']:+,.0f}")
out = [f'# 伸縮ガラスクリーナーの広告セット（売価 {P}・原価 {C}）。印つき（utm_content）の注文で数える。12/19 は暫定']
out.append('■ 週ごと（日〜土・12/14 の週は 12/19 まで）')
for a, b in [('2026-11-09', '2026-11-15'), ('2026-11-16', '2026-11-22'), ('2026-11-23', '2026-11-29'), ('2026-11-30', '2026-12-06'), ('2026-12-07', '2026-12-13'), ('2026-12-14', '2026-12-19')]:
    for s in ('主', 'sabu'):
        out.append(row(s, a, b, f'{a[5:]}〜{b[5:]}'))
out.append('■ 直近')
for a, b, lab in [('2026-12-17', '2026-12-19', '3日（12/17〜19）'), ('2026-12-19', '2026-12-19', '12/19')]:
    for s in ('主', 'sabu', 'sabu 3'):
        if win(s, a, b)['cost']:
            out.append(row(s, a, b, lab))
out.append('■ sabu2（12/12〜13・止めた）')
out.append(row('sabu2', '2026-12-12', '2026-12-13', '2日'))
s3 = win('sabu 3', '2026-12-19', '2026-12-19')
out.append(f"■ sabu 3 の Meta が数えた購入 {s3['mp']:.0f}件（Shopify の印つきの注文は {s3['n']:.0f}件）")
open('glass_sabu_1220.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
