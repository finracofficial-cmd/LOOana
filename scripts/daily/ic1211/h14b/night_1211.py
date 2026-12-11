# 12/11 15時 ユーザー「夜中が連続で悪いのね」: 夜（D 22時〜D+1 8時台）を並べる
import json, datetime, collections, math, statistics as st
S = json.load(open('shop_hourly_1120_1211_h14_raw.json'))['data']
M = json.load(open('meta_hourly_1120_1211_h14_raw.json'))['data']
D = collections.defaultdict(collections.Counter)
def jst(h):
    t = datetime.datetime.strptime(h, '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9)
    return t
for r in S['s']['tableData']['rows']:
    t = jst(r['hour'])
    for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout'):
        D[t][k] += int(r[k])
for r in S['o']['tableData']['rows']:
    t = jst(r['hour']); D[t]['orders'] += int(r['orders']); D[t]['net'] += int(float(r['gross_sales'])) + int(float(r['discounts']))
for l in M.splitlines()[1:]:
    p = l.strip().split(','); t = datetime.datetime.strptime(p[0] + ' ' + p[1].strip('"')[:2], '%Y-%m-%d %H')
    D[t]['cost'] += float(p[2]); D[t]['clk'] += float(p[4])
def night(d):  # d 22時〜翌 8時台
    c = collections.Counter(); t0 = datetime.datetime.combine(d, datetime.time(22))
    for i in range(11): c.update(D[t0 + datetime.timedelta(hours=i)])
    return c
def day(d):  # 9〜21時台
    c = collections.Counter(); t0 = datetime.datetime.combine(d, datetime.time(9))
    for i in range(13): c.update(D[t0 + datetime.timedelta(hours=i)])
    return c
out = ['夜＝D 22時〜D+1 8時台（11時間）｜昼＝D 9〜21時台', '']
rows = []
for i in range(21):
    d = datetime.date(2026, 11, 20) + datetime.timedelta(days=i)
    n = night(d)
    rows.append((d, n))
P = rows[:-3]
cr = sum(n['sessions_with_cart_additions'] for _, n in P) / sum(n['sessions'] for _, n in P)
pr = sum(n['orders'] for _, n in P) / sum(n['sessions'] for _, n in P)
oc = sum(n['orders'] for _, n in P) / sum(n['cost'] for _, n in P)
out.append(f'基準（11/20〜12/07 の夜 18回の合計）: カートに入れる {100*cr:.2f}%・来訪あたり購入 {100*pr:.2f}%')
def pois_le(k, lam): return sum(math.exp(-lam + x * math.log(lam) - math.lgamma(x + 1)) for x in range(int(k) + 1))
for d, n in rows:
    s = n['sessions']; ca = n['sessions_with_cart_additions']; o = n['orders']
    e_ca = cr * s; e_o = oc * n['cost']
    out.append(f"{d.strftime('%m/%d')}〜{(d+datetime.timedelta(days=1)).strftime('%m/%d')} 来訪 {s:4d}・カート {ca:3d}（{100*ca/s:.1f}%｜見込み {e_ca:.1f}・以下 {100*pois_le(ca,e_ca):.0f}%）・注文 {o:2d}（広告費からの見込み {e_o:.1f}・以下 {100*pois_le(o,e_o):.0f}%）・広告費 {n['cost']:,.0f}・1人 {n['cost']/max(n['clk'],1):.0f}円")
# 窓ごとの揺れ（18回）
rates = [n['sessions_with_cart_additions'] / n['sessions'] for _, n in P]
out.append(f"18回の夜のカートに入れる割合: {100*min(rates):.1f}〜{100*max(rates):.1f}%（平均 {100*st.mean(rates):.2f}%・標準偏差 {100*st.pstdev(rates):.2f}pt）")
for d, n in rows[-3:]:
    r = n['sessions_with_cart_additions'] / n['sessions']
    out.append(f"  {d.strftime('%m/%d')} の夜 {100*r:.2f}% ＝ 平均から {(r-st.mean(rates))/st.pstdev(rates):+.1f}σ・18回のうちこれより低い夜 {sum(1 for x in rates if x < r)}")
# 昼（9〜21時台）は同じ日に落ちたか
out.append('')
out.append('昼（9〜21時台）のカートに入れる割合')
for i in range(21):
    d = datetime.date(2026, 11, 20) + datetime.timedelta(days=i)
    c = day(d)
    out.append(f"  {d.strftime('%m/%d')} 来訪 {c['sessions']:4d}・カート {100*c['sessions_with_cart_additions']/c['sessions']:.1f}%・注文 {c['orders']}")
open('night_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
