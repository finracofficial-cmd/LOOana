# 12/11 15時 ユーザー「なんでこんな悪いのかきれそう」: 0〜15時台を過去21日の同じ時刻と比べる
import json, datetime, collections, math, statistics as st
S = json.load(open('shop_hourly_1120_1211_h15_raw.json'))['data']
M = json.load(open('meta_hourly_1120_1211_h15_raw.json'))['data']
H = 14  # 0〜14時台
def jst(h):  # '2026-11-19T15:00:00Z' -> (date, hour) JST
    t = datetime.datetime.strptime(h, '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9)
    return t.date().isoformat(), t.hour
D = collections.defaultdict(lambda: collections.Counter())
for r in S['s']['tableData']['rows']:
    d, h = jst(r['hour'])
    for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout'):
        D[(d, h)][k] += int(r[k])
for r in S['o']['tableData']['rows']:
    d, h = jst(r['hour'])
    D[(d, h)]['orders'] += int(r['orders']); D[(d, h)]['net'] += int(float(r['gross_sales'])) + int(float(r['discounts']))
for l in M.splitlines()[1:]:
    p = l.strip().split(',')
    d = p[0]; h = int(p[1].strip('"')[:2])
    D[(d, h)]['cost'] += float(p[2]); D[(d, h)]['imp'] += float(p[3]); D[(d, h)]['clk'] += float(p[4]) if p[4] != 'null' else 0.0
def win(d, h0, h1):
    c = collections.Counter()
    for h in range(h0, h1 + 1): c.update(D[(d, h)])
    return c
today = '2026-12-11'
days = [(datetime.date(2026, 12, 11) - datetime.timedelta(days=i)).isoformat() for i in range(1, 22)]
out = []
def block(h0, h1, label):
    t = win(today, h0, h1); P = [win(d, h0, h1) for d in days]
    def rng(f):
        v = [f(p) for p in P]; return min(v), st.median(v), max(v), sum(1 for x in v if x < f(t))
    rows = [
        ('注文', lambda c: c['orders'], '{:.0f}'),
        ('来訪', lambda c: c['sessions'], '{:.0f}'),
        ('広告費', lambda c: c['cost'], '{:,.0f}'),
        ('売上÷広告費', lambda c: c['net'] / c['cost'] if c['cost'] else 0, '{:.2f}'),
        ('1人呼ぶ値段', lambda c: c['cost'] / c['clk'] if c['clk'] else 0, '{:.0f}'),
        ('クリック率%', lambda c: 100 * c['clk'] / c['imp'] if c['imp'] else 0, '{:.2f}'),
        ('広告費1000円あたり来訪', lambda c: 1000 * c['sessions'] / c['cost'] if c['cost'] else 0, '{:.1f}'),
        ('カートに入れる%', lambda c: 100 * c['sessions_with_cart_additions'] / c['sessions'], '{:.2f}'),
        ('決済画面→完了%', lambda c: 100 * c['sessions_that_completed_checkout'] / c['sessions_that_reached_checkout'] if c['sessions_that_reached_checkout'] else 0, '{:.1f}'),
        ('来訪あたり購入%', lambda c: 100 * c['orders'] / c['sessions'], '{:.2f}'),
    ]
    out.append(f'■ {label}（{h0}〜{h1}時台・過去21日 {days[-1]}〜{days[0]} の同じ時刻）')
    for name, f, fmt in rows:
        lo, me, hi, below = rng(f)
        out.append(f'  {name}: 今日 ' + fmt.format(f(t)) + '｜21日 ' + fmt.format(lo) + '〜' + fmt.format(hi) + '（中央値 ' + fmt.format(me) + f'・今日より低い日 {below}/21）')
    # 注文の見込み: 21日の 注文÷広告費 の中央値 × 今日の広告費 と 来訪×3%
    r = st.median([p['orders'] / p['cost'] for p in P]); exp = r * t['cost']
    k = t['orders']; cdf = sum(math.exp(-exp + x * math.log(exp) - math.lgamma(x + 1)) for x in range(k + 1))
    out.append(f'  注文の見込み（広告費から）{exp:.1f}件 → {k}件以下 {100*cdf:.0f}%｜来訪×3% ＝ {0.03*t["sessions"]:.1f}件')
    return t
block(0, 15, "今日 0〜15時台")
block(0, 8, '今日 0〜8時台')
block(9, 15, "今日 9〜15時台")
# 時間ごと
out.append('■ 時間ごと（今日）: 来訪・カート・注文・広告費・1人呼ぶ値段')
for h in range(0, 16):
    c = D[(today, h)]
    out.append(f"  {h:2d}時台 来訪 {c['sessions']:4d}・カート {c['sessions_with_cart_additions']:3d}（{100*c['sessions_with_cart_additions']/max(c['sessions'],1):.1f}%）・注文 {c['orders']:2d}・広告費 {c['cost']:,.0f}・1人 {c['cost']/max(c['clk'],1):.0f}円")
open('today_h15_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
