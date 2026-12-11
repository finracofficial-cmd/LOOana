# -*- coding: utf-8 -*-
"""12/11 13時台 ユーザー「なんでこんなパフォーマンス悪いんだ？？深く分析して」
入力: shop_funnel_1113_1211_raw.json（Shopify 日ごと・時間ごとの来訪〜購入と売上）
      meta_daily_1113_1211_raw.json・meta_hourly_1120_1211_h13_raw.json（Meta）
"""
import json, math, datetime, statistics as st, collections, os
H = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(H, 'shop_funnel_1113_1211_raw.json')))['data']
def tab(k): return S[k]['tableData']['rows']
def meta(f):
    t = json.load(open(os.path.join(H, f)))['data']['data']
    lines = t.split('\n')[1:]
    out = []
    for l in lines:
        l = l.strip()
        if not l: continue
        if '"' in l:
            a, rest = l.split(',"', 1); hr, rest = rest.split('",', 1)
            v = [a, hr] + rest.split(',')
        else:
            v = l.split(',')
        out.append(v)
    return out
num = lambda x: 0 if x in (None, 'null', '') else float(x)

# ---- 日ごと
D = collections.OrderedDict()
for r in tab('s'):
    D[r['day']] = dict(ses=num(r['sessions']), cart=num(r['sessions_with_cart_additions']),
                       chk=num(r['sessions_that_reached_checkout']), done=num(r['sessions_that_completed_checkout']))
for r in tab('o'):
    D[r['day']].update(ord=num(r['orders']), sales=num(r['gross_sales']) + num(r['discounts']), items=num(r['net_items_sold']))
for v in meta('meta_daily_1113_1211_raw.json'):
    D[v[0]].update(cost=num(v[1]), imp=num(v[2]), clk=num(v[3]), matc=num(v[4]), mpur=num(v[5]))

def agg(days):
    a = collections.Counter()
    for d in days:
        for k, x in D[d].items(): a[k] += x
    return a
def m(a):
    return dict(cost=a['cost'], cpm=a['cost'] / a['imp'] * 1000, ctr=a['clk'] / a['imp'] * 100,
                cpc=a['cost'] / a['clk'], vpy=a['ses'] / a['cost'] * 1000,
                cart=a['cart'] / a['ses'] * 100, chk=a['chk'] / a['cart'] * 100, done=a['done'] / a['chk'] * 100,
                pur=a['ord'] / a['ses'] * 100, aov=a['sales'] / a['ord'], roas=a['sales'] / a['cost'],
                matc=a['matc'] / a['clk'] * 100, mpur=a['mpur'] / a['clk'] * 100, ord=a['ord'], ses=a['ses'])
days = [d for d in D if d <= '2026-12-10']
out = []
P = out.append
P('■ 週ごと（Shopify の来訪〜購入・Meta アカウント全体）')
P('期間｜広告費/日｜見せる値段｜押す割合｜1人呼ぶ値段｜広告費千円あたり来訪｜カートに入れる｜決済画面へ(カート比)｜決済の完了｜来訪あたり購入｜1注文｜売上÷広告費｜Metaカート/クリック｜Meta購入/クリック')
W = [('11/13〜19', '2026-11-13', '2026-11-19'), ('11/20〜26', '2026-11-20', '2026-11-26'),
     ('11/27〜12/03', '2026-11-27', '2026-12-03'), ('12/04〜07', '2026-12-04', '2026-12-07'), ('12/08〜10', '2026-12-08', '2026-12-10')]
WM = {}
for lab, a, b in W:
    ds = [d for d in days if a <= d <= b]; x = m(agg(ds)); WM[lab] = x
    P(f"{lab}｜{x['cost']/len(ds):,.0f}｜{x['cpm']:,.0f}｜{x['ctr']:.2f}%｜{x['cpc']:.0f}円｜{x['vpy']:.1f}｜{x['cart']:.2f}%｜{x['chk']:.1f}%｜{x['done']:.1f}%｜{x['pur']:.2f}%｜{x['aov']:,.0f}｜{x['roas']:.2f}｜{x['matc']:.1f}%｜{x['mpur']:.2f}%")

# ---- 分解: 直近3日（12/08〜10）↔ 前14日（11/24〜12/07）
P('')
P('■ 売上÷広告費の分解（直近3日 12/08〜10 ↔ 前14日 11/24〜12/07）')
cur = m(agg([d for d in days if '2026-12-08' <= d <= '2026-12-10']))
pre = m(agg([d for d in days if '2026-11-24' <= d <= '2026-12-07']))
parts = [('広告費千円あたり来訪', 'vpy'), ('カートに入れる', 'cart'), ('決済画面へ（カート比）', 'chk'), ('決済の完了', 'done'), ('1注文の売上', 'aov')]
tot = math.log(cur['roas'] / pre['roas'])
P(f"売上÷広告費 {pre['roas']:.2f} → {cur['roas']:.2f}（×{cur['roas']/pre['roas']:.3f}）")
for lab, k in parts:
    r = cur[k] / pre[k]
    P(f"  {lab}: {pre[k]:.2f} → {cur[k]:.2f}（×{r:.3f}・下がり分の {math.log(r)/tot*100:.0f}%）")
P(f"  参考: 1人呼ぶ値段 {pre['cpc']:.0f} → {cur['cpc']:.0f}円・見せる値段 {pre['cpm']:,.0f} → {cur['cpm']:,.0f}・押す割合 {pre['ctr']:.2f} → {cur['ctr']:.2f}%・Meta カート/クリック {pre['matc']:.1f} → {cur['matc']:.1f}%")

# ---- 3日の窓どうしのぶれ（11/13〜12/07 の3日の窓 24個）
P('')
P('■ 直近3日は、3日の窓どうしのぶれの中か（11/13〜12/07 を3日ずつずらした窓と比べる）')
win = []
for i in range(len(days)):
    ds = days[i:i + 3]
    if len(ds) == 3 and ds[-1] <= '2026-12-07': win.append(m(agg(ds)))
for lab, k in [('売上÷広告費', 'roas'), ('来訪あたり購入', 'pur'), ('カートに入れる', 'cart'), ('決済の完了', 'done'),
               ('広告費千円あたり来訪', 'vpy'), ('1人呼ぶ値段', 'cpc'), ('Meta カート/クリック', 'matc'), ('1注文の売上', 'aov')]:
    xs = [w[k] for w in win]; mu = st.mean(xs); sd = st.pstdev(xs)
    lo = sum(1 for x in xs if x <= cur[k])
    P(f"  {lab}: 直近 {cur[k]:.2f}｜窓 {min(xs):.2f}〜{max(xs):.2f}（平均 {mu:.2f}）｜{(cur[k]-mu)/sd:+.1f}σ｜これ以下の窓 {lo}/{len(xs)}")

# ---- 日ごと（直近14日）
P('')
P('■ 日ごと（直近14日）')
P('日｜注文｜来訪｜カートに入れる｜決済の完了｜来訪あたり購入｜1人呼ぶ値段｜売上÷広告費｜Metaカート/クリック')
for d in days[-14:] + ['2026-12-11']:
    x = m(agg([d]))
    tag = '（13時台途中）' if d == '2026-12-11' else ''
    P(f"{d[5:]}{tag}｜{x['ord']:.0f}｜{x['ses']:.0f}｜{x['cart']:.2f}%｜{x['done']:.0f}%｜{x['pur']:.2f}%｜{x['cpc']:.0f}｜{x['roas']:.2f}｜{x['matc']:.1f}%")

# ---- 今日 0〜12時台 ↔ 過去21日の同じ時刻
P('')
P('■ 今日 0〜12時台 ↔ 過去21日（11/20〜12/10）の同じ時刻')
def jst(u):
    t = datetime.datetime.strptime(u, '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9)
    return t.strftime('%Y-%m-%d'), t.hour
HS = collections.defaultdict(collections.Counter)
for r in tab('hs'):
    d, h = jst(r['hour'])
    if h <= 12:
        HS[d]['ses'] += num(r['sessions']); HS[d]['cart'] += num(r['sessions_with_cart_additions'])
        HS[d]['chk'] += num(r['sessions_that_reached_checkout']); HS[d]['done'] += num(r['sessions_that_completed_checkout'])
for r in tab('ho'):
    d, h = jst(r['hour'])
    if h <= 12:
        HS[d]['ord'] += num(r['orders']); HS[d]['sales'] += num(r['gross_sales']) + num(r['discounts'])
for v in meta('meta_hourly_1120_1211_h13_raw.json'):
    h = int(v[1][:2])
    if h <= 12:
        HS[v[0]]['cost'] += num(v[2]); HS[v[0]]['imp'] += num(v[3]); HS[v[0]]['clk'] += num(v[4]); HS[v[0]]['matc'] += num(v[5])
past = [d for d in sorted(HS) if '2026-11-20' <= d <= '2026-12-10']
def hm(a):
    return dict(ord=a['ord'], ses=a['ses'], cost=a['cost'], roas=a['sales'] / a['cost'], cart=a['cart'] / a['ses'] * 100,
                done=a['done'] / a['chk'] * 100 if a['chk'] else 0, pur=a['ord'] / a['ses'] * 100,
                cpc=a['cost'] / a['clk'], vpy=a['ses'] / a['cost'] * 1000, matc=a['matc'] / a['clk'] * 100,
                aov=a['sales'] / a['ord'] if a['ord'] else 0)
T = hm(HS['2026-12-11']); PM = [hm(HS[d]) for d in past]
for lab, k in [('注文', 'ord'), ('来訪', 'ses'), ('広告費', 'cost'), ('売上÷広告費', 'roas'), ('カートに入れる', 'cart'),
               ('決済の完了', 'done'), ('来訪あたり購入', 'pur'), ('1人呼ぶ値段', 'cpc'), ('広告費千円あたり来訪', 'vpy'),
               ('Meta カート/クリック', 'matc'), ('1注文の売上', 'aov')]:
    xs = sorted(p[k] for p in PM)
    lo = sum(1 for x in xs if x < T[k])
    P(f"  {lab}: 今日 {T[k]:,.2f}｜21日 {xs[0]:,.2f}〜{xs[-1]:,.2f}（真ん中 {xs[10]:,.2f}）｜今日より低い日 {lo}/21")
# 来訪×3%・広告費からの注文の見込み
past_tot = collections.Counter()
for d in past:
    for k, x in HS[d].items(): past_tot[k] += x
exp_cost = HS['2026-12-11']['cost'] * past_tot['ord'] / past_tot['cost']
exp_ses = HS['2026-12-11']['ses'] * past_tot['ord'] / past_tot['ses']
def pois_le(k, lam): return sum(math.exp(-lam + x * math.log(lam) - math.lgamma(x + 1)) for x in range(int(k) + 1))
P(f"  注文 {T['ord']:.0f}: 広告費からの見込み {exp_cost:.1f}（この数以下 {pois_le(T['ord'], exp_cost)*100:.0f}%）・来訪からの見込み {exp_ses:.1f}（{pois_le(T['ord'], exp_ses)*100:.0f}%）")
# 21日の注文のばらつきは数の少なさの何倍か（広告費で割り戻した見込みとの比）
ratios = [HS[d]['ord'] / (HS[d]['cost'] * past_tot['ord'] / past_tot['cost']) for d in past]
P(f"  21日の「注文 ÷ 広告費からの見込み」: {min(ratios):.2f}〜{max(ratios):.2f}・今日 {T['ord']/exp_cost:.2f}")

open(os.path.join(H, 'deep_1211.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
