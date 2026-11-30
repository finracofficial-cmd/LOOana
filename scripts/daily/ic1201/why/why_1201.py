# -*- coding: utf-8 -*-
"""12/01 ユーザー「なんで昨日の効率悪かったん？」。11/30 の倍率を 1注文の粗利 × 注文÷クリック ÷ クリック1回の値段（CPM ÷ クリック率）に分け、前7日・前30日と比べる。
ic1128/why/why_1128.py の①②と同じやり方。入力: w1130.py（data/daily/*.csv）・daily_order_bands.csv・o1130/meta_acct_daily_1004_1130.txt。11/30 の広告費は 12/01 00時台の暫定"""
import io, contextlib, os, csv, math
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1130.py').read(), g)
A, ALLD, agg, WIN, ACCT = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT']
out = []
def P(s=''): print(s); out.append(s)
T = '2026-11-30'
def tot(days):
    k = 'y' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return sum(N.values()), sum(K.values()), ACCT(days), N, K
ple = lambda k, l: sum(math.exp(-l + i * math.log(l) - math.lgamma(i + 1)) for i in range(k + 1))
ORD = {r['date']: int(r['orders']) for r in csv.DictReader(open('data/daily/daily_order_bands.csv'))}
AC = {}
for l in open('scripts/daily/o1130/meta_acct_daily_1004_1130.txt'):
    if l[0] == '#': continue
    r = l.strip().split(','); AC[r[0]] = (int(r[1]), int(r[2]), int(r[4]))
def parts(days):
    s, k, a, _, _ = tot(days); o = sum(ORD[d] for d in days); c = sum(AC[d][2] for d in days); i = sum(AC[d][1] for d in days); ma = sum(AC[d][0] for d in days)
    return dict(n=len(days), gp=s - k, ad=a, o=o, c=c, i=i, m=(s - k) / a, gpo=(s - k) / o, oc=o / c, cpc=a / c, cpm=ma / i * 1000, ctr=c / i)
t = parts([T]); p7 = parts(ALLD[-8:-1]); p30 = parts(ALLD[-31:-1]); assert ALLD[-8] == '2026-11-23' and ALLD[-31] == '2026-10-31'
P('■ ① 11/30 の倍率の中身（倍率 ＝ 1注文の粗利 × 注文÷クリック ÷ クリック1回の値段。クリック1回の値段 ＝ CPM ÷ クリック率）')
for lab, x in (('11/30', t), ('前7日（11/23〜29）', p7), ('前30日（10/31〜11/29）', p30)):
    P(f"  {lab}: 倍率 {x['m']:.2f}｜1注文の粗利 {x['gpo']:,.0f}円｜注文÷クリック {x['oc']:.2%}（注文 {x['o']/x['n']:.0f}/日・クリック {x['c']/x['n']:,.0f}/日）｜クリック1回 {x['cpc']:.1f}円（CPM {x['cpm']:,.0f}・クリック率 {x['ctr']:.2%}）｜利益 {(x['gp']-x['ad'])/x['n']:,.0f}/日・広告費 {x['ad']/x['n']:,.0f}/日")
for lab, b in (('前7日', p7), ('前30日', p30)):
    P(f"  11/30 ÷ {lab}: 倍率 ×{t['m']/b['m']:.2f} ＝ 1注文の粗利 ×{t['gpo']/b['gpo']:.2f} × 注文÷クリック ×{t['oc']/b['oc']:.2f} ÷ クリック1回の値段 ×{t['cpc']/b['cpc']:.2f}（CPM ×{t['cpm']/b['cpm']:.2f}・クリック率 ×{t['ctr']/b['ctr']:.2f}）")
e = t['c'] * p7['oc']
P(f"  注文数: クリック {t['c']:,} × 前7日の 注文÷クリック ＝ 見込み {e:.1f}件 → 実際 {t['o']}件（{t['o']}件以下 {ple(t['o'], e):.0%}）")
for lab, b in (('前7日', p7), ('前30日', p30)):
    ad2 = t['c'] * b['cpc']; P(f"  もし同じクリック数（{t['c']:,}）を {lab} の値段（{b['cpc']:.1f}円）で買えていたら: 広告費 {ad2:,.0f}（実際 {t['ad']:,.0f}・差 {t['ad']-ad2:+,.0f}）→ 倍率 {t['gp']/ad2:.2f}・利益 {t['gp']-ad2:,.0f}（実際 {t['gp']-t['ad']:,.0f}）")
s, k, a, N, K = tot([T]); lo = []; hi = []
for n in sorted({x for x in set(N) | set(g['MAP']) | set(g['MULTI']) if A([T], x)}, key=lambda x: -A([T], x)):
    gp = N.get(n, 0) - K.get(n, 0); ad = A([T], n); (lo if gp < ad else hi).append((n, gp, ad))
P('■ ② 11/30 の損益分岐（倍率 1.0）')
P(f"  1.0 を下回った商品 {len(lo)}本: 広告費 {sum(x[2] for x in lo):,.0f}（{sum(x[2] for x in lo)/a:.0%}）・利益 {sum(x[1]-x[2] for x in lo):+,.0f} ／ " + '・'.join(f'{n} {gp/ad:.2f}' for n, gp, ad in lo))
P(f"  1.0 以上の商品 {len(hi)}本: 広告費 {sum(x[2] for x in hi):,.0f}（{sum(x[2] for x in hi)/a:.0%}）・利益 {sum(x[1]-x[2] for x in hi):+,.0f}")
for d in ALLD[-8:-1]:
    s_, k_, a_, N_, K_ = tot([d]); l_ = [(n, N_.get(n, 0) - K_.get(n, 0), A([d], n)) for n in {x for x in set(N_) | set(g['MAP']) | set(g['MULTI']) if A([d], x)}]; l_ = [x for x in l_ if x[1] < x[2]]
    P(f"    {d[5:]}: 1.0 未満 {len(l_)}本・広告費の {sum(x[2] for x in l_)/a_:.0%}・店の倍率 {(s_-k_)/a_:.2f}")
open(D0 + 'why_1201.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
