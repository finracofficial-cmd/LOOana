# -*- coding: utf-8 -*-
"""12/25 定例: 基準8（同じ商品に広告セットが2つ以上あるときの配分）。物差し＝広告セットごとの 売上÷広告費（Shopify・utm_content の印つきの注文）。
7週（11/02〜12/20・週は月曜始まり・12/21 からの週はまだ3日なので入れない）で 15%以上の差があり、直近14日（12/11〜12/24）も同じ向き → 低い方の日予算の2割を高い方へ。
入力: o1224/extras_1224_raw.json（alloc_glass・alloc_wfix）・o1224/ad_level_1026_1224.txt・data/daily/daily_utm_content.csv"""
import json, collections, datetime, csv, math, os
os.chdir('/home/user/LOOana'); D0 = 'scripts/daily/o1224/'
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open(D0 + 'ad_level_1026_1224.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[(c, a_)][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
EX = json.load(open(D0 + 'extras_1224_raw.json'))['data']
UD = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
for r in csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')): x = UD[r['utm_content']][r['date']]; x[0] += int(r['orders']); x[1] += int(r['gross']) - int(r['disc'])
wk = lambda d: (lambda dd: (dd - datetime.timedelta(days=dd.weekday())).isoformat())(datetime.date.fromisoformat(d))
SETS = {'alloc_glass': ('伸縮ガラスクリーナー', (('伸縮ガラスクリーナー', '主', ('52565416390412', '52590122221812', '52585522589612', '52585522590812', '52585513475212')), ('伸縮ガラスクリーナー sabu', 'sabu', ('52574893796212',)))),
        'alloc_wfix': ('W固定スマホ車載ホルダー', (('W固定スマホ車載ホルダー', '主', ('52575817432012', '52575817434812', '52550574687012')), ('W固定スマホ車載ホルダー -sab', '-sab', ('52576417698612',))))}
out = []
def P(s=''): print(s); out.append(s)
for key, (camp, sets) in SETS.items():
    rows = [dict(week=r['week'][:10], c=r['order_utm_content'], o=int(r['orders']), s=float(r['gross_sales']) + float(r['discounts'])) for r in EX[key]['tableData']['rows'] if '2026-11-02' <= r['week'][:10] <= '2026-12-14']
    weeks = sorted({r['week'] for r in rows}); assert weeks[0] == '2026-11-02' and len(weeks) == 7, weeks
    P(f'■ {camp}: 週ごとの 売上÷広告費（印つき）｜' + '・'.join(lab for _, lab, _ in sets))
    T = {}; wins = collections.Counter()
    for aset, lab, ids in sets: T[lab] = [0, 0, 0, 0.0]
    for w in weeks:
        rr = {}
        for aset, lab, ids in sets:
            ds = [d for d in R[(camp, aset)] if wk(d) == w]; c = sum(R[(camp, aset)][d][0] for d in ds); k = sum(R[(camp, aset)][d][2] for d in ds)
            o = sum(r['o'] for r in rows if r['week'] == w and r['c'] in ids); s = sum(r['s'] for r in rows if r['week'] == w and r['c'] in ids)
            rr[lab] = (s / c, c / k, o / k * 100, c / len(ds)); t = T[lab]; t[0] += c; t[1] += k; t[2] += o; t[3] += s
        (la, a), (lb, b) = list(rr.items()); wins[la if a[0] > b[0] else lb] += 1
        P(f"  {w[5:]}〜: " + '｜'.join(f"{lab} {v[0]:.2f}（1人 {v[1]:.0f}円・来た100人に {v[2]:.2f}件・{v[3]:,.0f}円/日）" for lab, v in rr.items()))
    (la, a), (lb, b) = list(T.items()); ra, rb = a[3] / a[0], b[3] / b[0]
    P(f"  7週の合計（11/02〜12/20）: {la} 売上÷広告費 {ra:.2f}（広告費 {a[0]:,}・注文 {a[2]}・来た100人に {a[2]/a[1]*100:.2f}件・1人 {a[0]/a[1]:.0f}円）｜{lb} {rb:.2f}（{b[0]:,}・{b[2]}・{b[2]/b[1]*100:.2f}件・{b[0]/b[1]:.0f}円）→ 差 {abs(ra/rb-1) if ra > rb else abs(rb/ra-1):.0%}（{la if ra > rb else lb} が上）・上だった週 {la} {wins[la]}/7・{lb} {wins[lb]}/7")
    L14 = [(datetime.date(2026, 12, 24) - datetime.timedelta(i)).isoformat() for i in range(14)]; r14 = {}
    for aset, lab, ids in sets:
        c = sum(R[(camp, aset)][d][0] for d in L14 if d in R[(camp, aset)]); k = sum(R[(camp, aset)][d][2] for d in L14 if d in R[(camp, aset)])
        o = sum(UD[i][d][0] for i in ids for d in L14 if d in UD[i]); s = sum(UD[i][d][1] for i in ids for d in L14 if d in UD[i]); r14[lab] = (s / c, o, c, k)
    P(f"  直近14日（12/11〜12/24）: " + '｜'.join(f"{lab} {v[0]:.2f}（注文 {v[1]}・広告費 {v[2]:,}・1人 {v[2]/v[3]:.0f}円）" for lab, v in r14.items()))
    hi = la if ra > rb else lb; lo = lb if hi == la else la; d7 = max(ra, rb) / min(ra, rb) - 1; same = r14[hi][0] > r14[lo][0]
    se = math.sqrt(1 / T[la][2] + 1 / T[lb][2]); rat = (T[hi][3] / T[hi][0]) / (T[lo][3] / T[lo][0])
    P(f"  → 7週の差 {d7:.0%}（線 15%）・直近14日も同じ向き: {'はい' if same else 'いいえ'} ＝ {'寄せる（' + lo + ' の日予算の2割を ' + hi + ' へ）' if d7 >= 0.15 and same else '寄せない（同じ割合のまま）'}｜注文数から見た比の幅 ×{rat*math.exp(-2*se):.2f}〜×{rat*math.exp(2*se):.2f}")
    P('')
# 2026-12-16 ユーザー「広告間のリバランスも日々の提案に入れてね」: ナノガラス脱毛パッド２ と 冬テスト も毎朝並べる。
# 冬テストは 12/06 開始なので 7週は無い → 出してからの通算で 15%以上の差があり、直近7日も同じ向き → 低い方の日予算の2割を高い方へ（商品の合計は変えない）
END = '2026-12-24'; START = '2026-12-06'
PAIR = (('ナノガラス脱毛パッド２', ('6982375685008',)), ('ナノガラス脱毛パッド２冬テスト', ('52591064841012',)))
SP = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0]))
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if START <= r['date'] <= END and 'ナノガラス脱毛パッド' in r['campaign']:
        x = SP[r['ad_id']][r['date']]; x[0] += float(r['cost']); x[1] += int(r['link_clicks'] or 0)
L7 = [(datetime.date.fromisoformat(END) - datetime.timedelta(i)).isoformat() for i in range(7)]
def agg(ids, days):
    c = sum(SP[i][d][0] for i in ids for d in days); k = sum(SP[i][d][1] for i in ids for d in days)
    o = sum(UD[i][d][0] for i in ids for d in days if d in UD[i]); s_ = sum(UD[i][d][1] for i in ids for d in days if d in UD[i])
    return c, k, o, s_
ALL = sorted({d for i in ('6982375685008', '52591064841012') for d in SP[i]})
P(f'■ ナノガラス脱毛パッド: 今の広告セット（広告A）｜冬テスト（{START[5:]}〜{END[5:]}・印つきの注文）')
TT = {}
for lab, ids in PAIR:
    c, k, o, s_ = agg(ids, ALL); c7, k7, o7, s7 = agg(ids, L7); TT[lab] = (s_ / c, s7 / c7, o, c)
    P(f"  {lab}: 通算 売上÷広告費 {s_/c:.2f}（広告費 {c:,.0f}・注文 {o}・来た100人に {o/k*100:.2f}件・1人 {c/k:.0f}円）｜直近7日 {s7/c7:.2f}（注文 {o7}・1人 {c7/k7:.0f}円）")
(la, a), (lb, b) = list(TT.items()); hi = la if a[0] > b[0] else lb; lo = lb if hi == la else la
dd = max(a[0], b[0]) / min(a[0], b[0]) - 1; same = TT[hi][1] > TT[lo][1]
P(f"  → 通算の差 {dd:.0%}（線 15%）・直近7日も同じ向き: {'はい' if same else 'いいえ'} ＝ {'寄せる（' + lo + ' の日予算の2割を ' + hi + ' へ）' if dd >= 0.15 and same else '寄せない（同じ割合のまま）'}")
P('')
open(D0 + 'alloc_1225.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
