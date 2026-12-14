# -*- coding: utf-8 -*-
"""12/15 朝: 保留していた判定の数字（Meta の 12/14 が 08:30 にそろったあと）。数字はすべてファイルから読む（打ち込まない）。
①3-B の「7日の消化」（広告セットごと・12/08〜12/14）＝ 広告費 ÷ その日の終わりの日予算の合計（budget-snapshots・部分の記録を重ねる）
②快適マジックインソール v4-2 の通算（12/13 11:21〜）: Meta の広告ごと（meta_adv_1213/1214）× Shopify の印つき注文（daily_utm_content.csv）
③伸縮ガラスクリーナーの 4-2（12/14 00:13 に上げた最初の終日＝12/14）は an1215_out.json の商品の倍率で見る"""
import csv, json, ast, collections, io, datetime
R = 'scripts/daily/'
# 原価（w1214.py の COST をそのまま読む）
src = open(R + 'w1214.py', encoding='utf-8').read(); t = ast.parse(src)
COST = next(ast.literal_eval(n.value) for n in t.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'COST')
# ① 日予算（その日の終わり）
rows = list(csv.DictReader(open('data/budget-snapshots.csv')))
labs = sorted({r['snapshot_date'] for r in rows})
state = {}; END = {}
for lab in labs:
    for r in rows:
        if r['snapshot_date'] == lab: state[(r['campaign'], r['adset'])] = int(r['daily_budget'])
    END[lab[:10]] = dict(state)   # その日のラベル（全体＋a〜）を全部重ねたあと＝その日の終わり
cost = collections.defaultdict(float)
for l in open(R + 'o1214/ad_level_1026_1214.txt'):
    if l[0] == '#': continue
    d, c, a, ad, co, *_ = l.rstrip('\n').split(','); cost[(d, a)] += float(co)
D7 = [str(datetime.date(2026, 12, 8) + datetime.timedelta(i)) for i in range(7)]
print('① 7日（12/08〜12/14）の消化（広告セット）')
for adset in ('ナノガラス脱毛パッド２', 'スマートノーズEMS美顔器v2', 'ナノガラス脱毛パッド２冬テスト', '伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'):
    b = [sum(v for (c, a), v in END[d].items() if a == adset) for d in D7]; s = [cost[(d, adset)] for d in D7]
    print(f'  {adset}: 広告費 {sum(s):,.0f} ÷ 日予算の合計 {sum(b):,} = {sum(s)/sum(b)*100:.1f}%｜日ごと ' + ' '.join(f'{x/y*100:.0f}' if y else '—' for x, y in zip(s, b)) + f'｜12/14 だけ除くと {sum(s[:-1])/sum(b[:-1])*100:.1f}%')
# ② v4-2
def ads(f):
    o = json.load(open(R + 'o1214/' + f, encoding='utf-8'))['data']['data'].split('\n'); out = []
    for l in o[1:]:
        if not l.strip(): continue
        c = next(csv.reader(io.StringIO(l.strip()))); out.append(c)
    return out
z = lambda x: 0.0 if x in ('null', '') else float(x)
U = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in csv.DictReader(open('data/daily/daily_utm_content.csv')):
    k = (r['date'], r['utm_content']); x = U[k]; x[0] += int(r['orders']); x[1] += int(r['gross']); x[2] += int(r['disc']); x[3] += int(r['items'])
cg = COST['快適マジックインソール']
print(f'\n② 快適マジックインソール v4-2（原価 {cg}・Meta の広告ごと × Shopify の印つき注文）')
tot = [0, 0, 0, 0, 0]
for f in ('meta_adv_1213_raw.json', 'meta_adv_1214_raw.json'):
    for c in ads(f):
        if c[2] != '快適マジックインソール v4-2': continue
        d, ad, aid = c[0], c[3], c[4]; co, imp, clk, atc, pur = z(c[5]), z(c[6]), z(c[7]), z(c[9]), z(c[10])
        o, g, dc, q = U[(d, aid)]; q = g // 3980; gp = g - dc - q * cg   # 印つきの個数（net_items_sold）は VIP特典の行も数えるので、売上（3,980円）から個数を出す
        print(f'  {d} 広告{ad}（{aid}）: 広告費 {co:,.0f}・クリック {clk:.0f}・1人 {co/clk if clk else 0:.0f}円・カート(Meta) {atc:.0f}・購入(Meta) {pur:.0f}｜印つき {o}注文 {q}個・粗利 {gp:,}・倍率 {gp/co if co else 0:.2f}')
        for i, v in enumerate((co, clk, o, q, gp)): tot[i] += v
co, clk, o, q, gp = tot
print(f'  通算（12/13 11:21〜12/14）: 広告費 {co:,.0f}・クリック {clk:.0f}・1人 {co/clk:.0f}円・印つき {o}注文 {q}個・粗利 {gp:,}・倍率 {gp/co:.2f}・利益 {gp-co:+,.0f}')
b14 = sum(v for (c, a), v in END['2026-12-14'].items() if a == '快適マジックインソール v4-2')
print(f'  12/14 の消化: {sum(z(c[5]) for c in ads("meta_adv_1214_raw.json") if c[2]=="快適マジックインソール v4-2"):,.0f} ÷ {b14:,}')
# ③ 商品の倍率（an1215_out.json）
OUT = {x['n']: x for x in json.load(open(R + 'o1214/an1215_out.json'))}
for n in ('伸縮ガラスクリーナー', '快適マジックインソール', 'ナノガラス脱毛パッド', 'スマートノーズEMS美顔器'):
    x = OUT[n]; print(f"③ {n}: 12/14 {x['m1']:.2f}・12/13 {x['m0']:.2f}・7日 {x['m7']:.2f}")
