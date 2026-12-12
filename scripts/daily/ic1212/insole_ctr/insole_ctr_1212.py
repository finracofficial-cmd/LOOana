# -*- coding: utf-8 -*-
"""12/12 17時台 ユーザー「インソールはクリック率は低下してるの？動画を変えるのが良いのか、そもそも商品として微妙になったのか」。
入力: data/daily/*.csv（〜12/11 の終日）・scripts/daily/w1211.py（商品ごとの売上・原価・広告費）・
shop_insole_lp_week_utm_raw.json（快適マジックインソールの商品ページに着いた来訪 → カート → 決済画面 → 購入・週×utm・8/10〜12/11）。数字はこのスクリプトに書かない。"""
import io, contextlib, json, csv, math, collections, os
os.chdir('/home/user/LOOana'); HERE = 'scripts/daily/ic1212/insole_ctr/'
out = []
def P(s=''): print(s); out.append(s)
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1211.py').read(), g)
WIN, agg, A, ALLD = g['WIN'], g['agg'], g['A'], g['ALLD']
NAME = '快適マジックインソール'
COST, PRICE = g['COST'][NAME], g['PRICE'][NAME]      # 原価・売価は1種類（w1211.py の表）
SALES = {}
for r in csv.DictReader(open('data/daily/daily_sales.csv', encoding='utf-8')):
    if r['name'] == NAME: SALES[r['date']] = (float(r['gross']), float(r['disc']))
def W(days):
    gr = sum(SALES.get(d, (0, 0))[0] for d in days); dc = sum(SALES.get(d, (0, 0))[1] for d in days)
    assert gr % PRICE == 0, gr                          # 売価で割り切れる＝個数が出る
    return gr - dc, gr / PRICE * COST
V = collections.defaultdict(collections.Counter); first = {}
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if NAME not in r['campaign']: continue
    c = V[r['date']]
    for k in ('cost', 'imp', 'link_clicks', 'video_3s'): c[k] += float(r[k] or 0)
    first[r['campaign']] = min(first.get(r['campaign'], r['date']), r['date'])
START = min(first.values()); V3 = min(v for k, v in first.items() if 'v3' in k); LAST = max(V)
def rng(a, b): return [d for d in ALLD if a <= d <= b]
S = json.load(open(HERE + 'shop_insole_lp_week_utm_raw.json'))['data']['w']; assert not S['parseErrors']
tot = collections.Counter(); SW = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
for r in S['tableData']['rows']:
    v = [int(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')]
    tot[r['utm_campaign']] += v[0]
    for i in range(4): SW[r['week'][:10]][r['utm_campaign']][i] += v[i]
CAMP = [k for k, _ in tot.most_common() if k][:2]          # 来訪の多い2つ＝旧キャンペーンと v3
def sess(weeks, mine=True):
    f = [0, 0, 0, 0]
    for w in weeks:
        for k, v in SW[w].items():
            if (k in CAMP) == mine:
                for i in range(4): f[i] += v[i]
    return f
bz = lambda k, n, p: sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(int(k) + 1))
WEEKS = sorted(SW)
PER = [('8月（出した月）', rng(START, '2026-08-31')), ('9月', rng('2026-09-01', '2026-09-30')), ('10月', rng('2026-10-01', '2026-10-31')),
       ('11/01〜' + (V3[5:].replace('-', '/')) + ' の前日（旧キャンペーンの最後）', [d for d in rng('2026-11-01', V3) if d < V3]),
       ('v3 1〜2週目', [d for d in ALLD if V3 <= d][:14]), ('v3 3〜4週目', [d for d in ALLD if V3 <= d][14:])]
R = {}
P(f'■ 快適マジックインソール: 同じ動画（{START[5:]}〜）の時期ごと（Meta と商品の損益・〜{LAST[5:]}）')
P('  時期｜広告費/日｜倍率｜見せる値段｜クリック率｜1人呼ぶ値段｜② 3秒まで見た｜③ 見た人が押す｜来た1人から残る粗利')
for lab, days in PER:
    s, k = W(days); a = A(days, NAME); m = collections.Counter()
    for d in days: m.update(V[d])
    gp = s - k; clk = m['link_clicks']
    R[lab] = dict(cpm=1000 * m['cost'] / m['imp'], ctr=clk / m['imp'], cpc=m['cost'] / clk, rpc=gp / clk, roas=gp / a, v2=m['video_3s'] / m['imp'], v3=clk / m['video_3s'], days=days)
    x = R[lab]
    P(f"  {lab}（{days[0][5:]}〜{days[-1][5:]}・{len(days)}日）｜{a/len(days):,.0f}円｜{x['roas']:.2f}｜{x['cpm']:,.0f}円｜{100*x['ctr']:.2f}%｜{x['cpc']:.0f}円｜{100*x['v2']:.1f}%｜{100*x['v3']:.1f}%｜{x['rpc']:.0f}円")
labs = [l for l, _ in PER]; a0, b0 = R[labs[0]], R[labs[-1]]
P(f"  {labs[0]} → {labs[-1]}: 倍率 {a0['roas']:.2f} → {b0['roas']:.2f}（×{b0['roas']/a0['roas']:.2f}）＝ 来た1人から残る粗利 ×{b0['rpc']/a0['rpc']:.2f} ÷ 1人呼ぶ値段 ×{b0['cpc']/a0['cpc']:.2f}（見せる値段 ×{b0['cpm']/a0['cpm']:.2f}・クリック率 ×{b0['ctr']/a0['ctr']:.2f}〔② ×{b0['v2']/a0['v2']:.2f}・③ ×{b0['v3']/a0['v3']:.2f}〕）")
la, lb, lc = math.log(b0['rpc'] / a0['rpc']), -math.log(b0['cpm'] / a0['cpm']), math.log(b0['ctr'] / a0['ctr']); tt = la + lb + lc
P(f"    倍率の下がりの内訳（対数で割り振り）: 来た人の買い方 {100*la/tt:.0f}%・見せる値段 {100*lb/tt:.0f}%・クリック率 {100*lc/tt:.0f}%")
P()
P('■ 商品ページに着いた「このキャンペーンから来た人」の買い方（Shopify・週の区切り〔月曜始まり〕）')
GR = [('8月', [w for w in WEEKS if w < '2026-08-31']), ('9月', [w for w in WEEKS if '2026-08-31' <= w < '2026-09-28']), ('10月', [w for w in WEEKS if '2026-09-28' <= w < '2026-11-02']),
      ('11月前半（旧）', [w for w in WEEKS if '2026-11-02' <= w < V3])]
v3w = [w for w in WEEKS if w >= V3]
GR += [('v3 1〜2週目', v3w[:2]), ('v3 3〜4週目', v3w[2:])] + [(f'　v3 {i+1}週目（{w[5:]}〜）', [w]) for i, w in enumerate(v3w)]
FR = {}
for lab, ws in GR:
    f = sess(ws); FR[lab] = f
    P(f"  {lab}: 来訪 {f[0]:,}・カートに入れる {100*f[1]/f[0]:.1f}%・決済画面からの完了 {100*f[3]/max(1,f[2]):.0f}%・来訪あたり購入 {100*f[3]/f[0]:.2f}%（{f[3]}件）")
base = [FR[l] for l in ('8月', '9月', '10月', '11月前半（旧）')]; bs = sum(f[0] for f in base); bp = sum(f[3] for f in base); bc = sum(f[1] for f in base); p0 = bp / bs
P(f"  旧キャンペーンの通算（8月〜v3 の前）: 来訪あたり購入 {100*p0:.2f}%（{bp}/{bs:,}）・カートに入れる {100*bc/bs:.1f}%")
for lab in ('v3 1〜2週目', 'v3 3〜4週目', f'　v3 {len(v3w)}週目（{v3w[-1][5:]}〜）'):
    f = FR[lab]; e = f[0] * p0; lo = bz(f[3], f[0], p0)
    P(f"    {lab.strip()}: 旧キャンペーンの通算の割合なら {e:.1f}件 → 実際 {f[3]}件（この数以下 {100*lo:.0f}%・この数以上 {100*(1-bz(f[3]-1, f[0], p0)):.0f}%）")
P()
P('■ 同じページに「ほかの入口」から着いた人（印なし・カタログ全部（テスト）・メールなど）')
pre = [w for w in WEEKS if w < V3]; f1 = sess(pre, False); f2 = sess(v3w, False)
P(f"  v3 の前（{pre[0][5:]}〜）: 来訪 {f1[0]:,}・購入 {f1[3]}（{100*f1[3]/f1[0]:.2f}%）｜v3 の4週: 来訪 {f2[0]}・購入 {f2[3]}（{100*f2[3]/f2[0]:.2f}%）＝前の割合なら {f2[0]*f1[3]/f1[0]:.1f}件 → {f2[3]}件以下は {100*bz(f2[3], f2[0], f1[3]/f1[0]):.0f}%（数が少なく、見分けられない）")
P()
P('■ 新しい動画で届くか（見せる値段は v3 3〜4週目のまま）')
cpm = b0['cpm']
for nm, rpc in (('v3 3〜4週目の買い方', b0['rpc']), ('8月〜10月の買い方', sum(R[l]['rpc'] * len(R[l]['days']) for l in labs[:3]) / sum(len(R[l]['days']) for l in labs[:3]))):
    P(f"  {nm}（来た1人から残る粗利 {rpc:.0f}円）: 倍率 1.25 に 1人 {rpc/1.25:.0f}円以下（クリック率 {cpm/(rpc/1.25)/10:.2f}%）・1.5 に {rpc/1.5:.0f}円以下（{cpm/(rpc/1.5)/10:.2f}%）｜いま 1人 {b0['cpc']:.0f}円・クリック率 {100*b0['ctr']:.2f}%｜クリック率が 8月の {100*a0['ctr']:.2f}% に戻ると 1人 {cpm/(a0['ctr']*1000):.0f}円・倍率 {rpc/(cpm/(a0['ctr']*1000)):.2f}")
open(HERE + 'insole_ctr_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
