# -*- coding: utf-8 -*-
"""12/06 00時台 ユーザー「広告調整はもう終わり。その他のアクション、もっと収益を出す・利益率を底上げする対応を知りたい」
11/25 の計算（ic1125/margin/margin_1125.py）と同じ見方を、直近7日（11/29〜12/05）・30日（11/06〜12/05）でやり直す。
利益率＝（売上−原価−広告費）÷売上＝粗利率 ×（1 − 1/倍率）。決済手数料（約3.35%）は引く前。数字は w1205.py（CSV の積み直し）。12/05 の広告費は暫定。
当たり1本の形は 11/25 と同じ（洗車ブラシ・ドアクッション・ワイパーの最初の14日の平均＝売上 45,663・広告費 17,113・利益 16,509/日）。"""
import io, contextlib, collections, os, csv, json
os.chdir('/home/user/LOOana'); g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1205.py').read(), g)
A, ALLD, agg, WIN, ACCT, CAT, MAP, MULTI = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT'], g['CAT'], g['MAP'], g['MULTI']
out = []
def P(s=''): print(s); out.append(s)
def tot(days):
    k = 'm' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return N, K
def pos(days):
    N, K = tot(days); s = sum(N.values()); k = sum(K.values()); a = ACCT(days); n = len(days)
    return dict(s=s / n, k=k / n, a=a / n, p=(s - k - a) / n, gm=(s - k) / s, m=(s - k) / a, r=(s - k - a) / s)
D7, D30 = ALLD[-7:], ALLD[-30:]
P('■ ① 店の今の位置')
for lab, ds in ((f'直近7日（{D7[0][5:]}〜{D7[-1][5:]}）', D7), (f'直近30日（{D30[0][5:]}〜{D30[-1][5:]}）', D30)):
    x = pos(ds); need = 1 / (1 - 0.30 / x['gm'])
    P(f"  {lab}: 売上 {x['s']:,.0f}/日・粗利率 {x['gm']:.1%}・広告費 {x['a']:,.0f}/日（売上の {x['a']/x['s']:.1%}）・倍率 {x['m']:.2f}・利益 {x['p']:,.0f}/日・利益率 {x['r']:.1%}｜30% に要る倍率 {need:.2f}（広告費は売上の {(x['gm']-0.30):.1%} まで）｜決済手数料 3.35% を引くと {x['r']-0.0335:.1%}")
P('■ ② 7日ずつ（さかのぼる）')
for i in range(6, 0, -1):
    ds = ALLD[-7 * i:len(ALLD) - 7 * (i - 1)] if i > 1 else ALLD[-7:]; x = pos(ds)
    P(f"  {ds[0][5:]}〜{ds[-1][5:]}: 利益率 {x['r']:.1%}・倍率 {x['m']:.2f}・粗利率 {x['gm']:.1%}・広告費 {x['a']:,.0f}/日・利益 {x['p']:,.0f}/日")
# 商品ごと
N7, K7 = tot(D7); N30, K30 = tot(D30)
names = set(N7) | {n for n in MAP if A(D7, n)} | {n for n in MULTI if A(D7, n)}
rows = []
for n in names:
    s, k, a = N7.get(n, 0), K7.get(n, 0), A(D7, n); s3, k3, a3 = N30.get(n, 0), K30.get(n, 0), A(D30, n)
    rows.append(dict(n=n, s=s, k=k, a=a, p=s - k - a, s30=s3, k30=k3, a30=a3))
P('■ ③ 商品ごと（直近7日・広告費の多い順）: 売上/日・粗利率・広告費/日・倍率・利益/日・利益率｜30% に要る倍率｜30日の倍率・利益率')
for r in sorted(rows, key=lambda r: -r['a']):
    if not r['a']: continue
    gm = (r['s'] - r['k']) / r['s'] if r['s'] else 0; need = 1 / (1 - 0.30 / gm) if gm > 0.30 else float('inf')
    m30 = (r['s30'] - r['k30']) / r['a30'] if r['a30'] else 0; r30 = (r['s30'] - r['k30'] - r['a30']) / r['s30'] if r['s30'] else 0
    P(f"  {r['n']}: 売上 {r['s']/7:,.0f}・粗利率 {gm:.0%}・広告費 {r['a']/7:,.0f}・倍率 {(r['s']-r['k'])/r['a']:.2f}・利益 {r['p']/7:+,.0f}・利益率 {r['p']/r['s'] if r['s'] else 0:.0%}｜要る倍率 {need:.2f}｜30日 {m30:.2f}・{r30:.0%}")
noad = [r for r in rows if not r['a']]; cat = CAT(D7)
P(f"  広告なしで売れた商品（7日）: 売上 {sum(r['s'] for r in noad)/7:,.0f}/日・粗利 {sum(r['s']-r['k'] for r in noad)/7:,.0f}/日｜カタログ全部（テスト）の広告費 {cat/7:,.0f}/日（売上は商品に分けられない）")
S = sum(N7.values()); K = sum(K7.values()); AD = ACCT(D7); base = dict(s=S / 7, k=K / 7, a=AD / 7)
def show(lab, s, k, a, extra=''): P(f"  {lab}: 売上 {s:,.0f}/日・広告費 {a:,.0f}/日・利益 {s-k-a:,.0f}/日・倍率 {(s-k)/a:.2f}・利益率 {(s-k-a)/s:.1%}{extra}")
P('■ ④ 広告を絞った場合（直近7日の実績から、線より下の商品の広告費と売上を丸ごと引いた見積もり）')
show('今のまま', base['s'], base['k'], base['a'])
for lab, th in (('倍率 1.0 未満を止める', 1.0), ('倍率 1.25 未満を止める', 1.25), ('倍率 1.5 未満を止める', 1.5)):
    cut = [r for r in rows if r['a'] and (r['s'] - r['k']) / r['a'] < th]
    show(lab, base['s'] - sum(r['s'] for r in cut) / 7, base['k'] - sum(r['k'] for r in cut) / 7, base['a'] - sum(r['a'] for r in cut) / 7, f"｜{len(cut)}本（広告費 {sum(r['a'] for r in cut)/7:,.0f}/日・利益 {sum(r['p'] for r in cut)/7:+,.0f}/日）: " + '・'.join(r['n'] for r in sorted(cut, key=lambda r: -r['a'])))
# 今夜の予算（12/06 00:2x）のまま、商品ごとの7日の買われ方（売上÷広告費・原価÷売上）が続いた場合
SN = {}
for r_ in csv.DictReader(open('data/budget-snapshots.csv')):
    if r_['snapshot_date'] in ('2026-12-06', '2026-12-06a'): SN[(r_['campaign'], r_['adset'])] = int(r_['daily_budget'])
BUD = collections.defaultdict(int)
for (c, a_), v in SN.items(): BUD[c] += v
CAMP = {'伸縮ガラスクリーナー': '伸縮ガラスクリーナー', 'ナノガラス脱毛パッド': 'ナノガラス脱毛パッド', '2WAY防眩サンバイザー': '2WAY防眩サンバイザー', 'W固定スマホ車載ホルダー': 'W固定スマホ車載ホルダー', 'スマートノーズEMS美顔器': 'スマートノーズEMS美顔器', '4-in-1マルチクリーナー': '4-in-1マルチクリーナー',
        'クリアビューレインガードフィルム': 'クリアビューレインガードフィルムv2', 'ワイド水切りワイパー': 'ワイド水切りワイパー', '快適マジックインソール': '快適マジックインソール', 'ナノガラス爪やすり': 'ナノガラス爪やすり', '360°マルチクリップ車載スマホホルダー': '360°マルチクリップ車載スマホホルダー', 'ワイパーリフレッシュツール': 'ワイパーリフレッシュツール'}
s2 = k2 = a2 = 0
for r in rows:
    if r['n'] in CAMP:
        b = BUD[CAMP[r['n']]]; assert b, r['n']; s2 += r['s'] / r['a'] * b; k2 += r['k'] / r['a'] * b; a2 += b
    elif not r['a']: s2 += r['s'] / 7; k2 += r['k'] / 7
a2 += BUD['カタログ全部（テスト）']; assert a2 == 179000, a2
P('■ ⑤ いまの日予算（12/06 00:2x・合計 179,000）を使い切り、商品ごとの直近7日の買われ方（売上÷広告費）が続いた場合の計算（見込みではなく当てはめ。止めた商品の広告費と売上は入れない）')
show('当てはめ', s2, k2, a2)
P('■ ⑥ そこへ積む手（⑤ を土台にした計算）')
HIT = dict(s=(57021 + 28471 + 51498) / 3, a=(18379 + 12932 + 20027) / 3, p=(19556 + 11295 + 18677) / 3); HIT['k'] = HIT['s'] - HIT['a'] - HIT['p']
for n in (1, 2, 3, 4): show(f'＋当たり {n}本', s2 + HIT['s'] * n, k2 + HIT['k'] * n, a2 + HIT['a'] * n)
low = [r for r in rows if r['n'] in CAMP and (r['s'] - r['k']) / r['a'] < 1.25]
ls = sum(r['s'] / r['a'] * BUD[CAMP[r['n']]] for r in low); lk = sum(r['k'] / r['a'] * BUD[CAMP[r['n']]] for r in low); la = sum(BUD[CAMP[r['n']]] for r in low)
show('7日の倍率 1.25 未満の商品（' + '・'.join(r['n'] for r in low) + f'）の予算 {la:,} を止める', s2 - ls, k2 - lk, a2 - la)
show('　同じ予算を当たり1本と同じ買われ方の商品に置き換える', s2 - ls + HIT['s'] / HIT['a'] * la, k2 - lk + HIT['k'] / HIT['a'] * la, a2)
gmm = (s2 - k2) / s2
for add in (10000, 20000, 30000): show(f'広告費のかからない売上が 1日 {add:,}円 増える（メール・検索・再購入。粗利率は店と同じ {gmm:.0%} として）', s2 + add, k2 + add * (1 - gmm), a2)
MA = {}
for l in open('scripts/daily/o1205/meta_acct_daily_1004_1205.txt'):
    if l[0] != '#': q = l.strip().split(','); MA[q[0]] = (int(q[1]), int(q[4]))
cpc7 = sum(MA[d][0] for d in D7) / sum(MA[d][1] for d in D7); pv = [d for d in ALLD if '2026-11-01' <= d <= '2026-11-24']; cpc0 = sum(MA[d][0] for d in pv) / sum(MA[d][1] for d in pv)
show(f'1人呼ぶ値段が 11/1〜24 の水準（{cpc0:.0f}円。直近7日は {cpc7:.0f}円）に戻る（同じ広告費で来る人が {cpc7/cpc0:.2f}倍・買い方は同じ）', s2 * cpc7 / cpc0, k2 * cpc7 / cpc0, a2)
open('scripts/daily/ic1206/margin/margin_1206.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
