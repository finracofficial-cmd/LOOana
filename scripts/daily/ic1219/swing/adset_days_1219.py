# 12/19 13時: 広告セットごとの日ごとの中身（1人呼ぶ値段＝見せる値段÷押す割合・カートに入れる割合・買った割合）
# 〜12/17 の Meta は data/daily/daily_ad_video.csv、12/18〜12/19 は meta_ad_1218_1219_raw.json、来訪と注文は shop_1205_1219_raw.json
import json, csv, collections, math, datetime, sys
sys.path.insert(0, '/home/user/LOOana/scripts/daily/ic1219/bad3')
src = open('/home/user/LOOana/scripts/daily/ic1219/bad3/bad3_1219.py', encoding='utf-8').read()
AS = eval(src[src.index('AS = [') + 5: src.index(']\nnum =') + 1])   # 3日の見直しと同じ広告セットと印の対応
D = json.load(open('shop_1205_1219_raw.json'))['data']
M = json.load(open('meta_ad_1218_1219_raw.json'))['data']['data'].splitlines()[1:]
num = lambda x: 0.0 if x in ('null', '', None) else float(x)
DAYS = [(datetime.date(2026, 12, 10) + datetime.timedelta(i)).isoformat() for i in range(10)]
meta = collections.defaultdict(lambda: [0.0] * 4)   # (name, day) -> cost, imp, clk, v3
ids = collections.defaultdict(set)
for l in M:
    p = [x.strip('"') for x in next(csv.reader([l.strip()]))]
    for name, (c, a), _ in AS:
        if p[1] == c and p[2] == a:
            m = meta[(name, p[0])]
            for i, v in enumerate(p[5:9]): m[i] += num(v)
            ids[name].add(p[4])
# 〜12/17 は保存した広告×日（広告IDで広告セットに寄せる。今日の取得に出ない古い広告IDは bad3 の取得からも足す）
B3 = json.load(open('/home/user/LOOana/scripts/daily/ic1219/bad3/meta_ad_1217_1219_raw.json'))['data']['data'].splitlines()[1:]
for l in B3:
    p = [x.strip('"') for x in next(csv.reader([l.strip()]))]
    for name, (c, a), _ in AS:
        if p[1] == c and p[2] == a: ids[name].add(p[4])
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv', encoding='utf-8')):
    if '2026-12-10' <= r['date'] <= '2026-12-17':
        for name in ids:
            if r['ad_id'] in ids[name]:
                m = meta[(name, r['date'])]
                for i, f in enumerate(['cost', 'imp', 'link_clicks', 'video_3s']): m[i] += num(r[f])
sess = collections.defaultdict(lambda: [0] * 4)
F = ['sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout']
for r in D['s']['tableData']['rows']:
    for name, _, keys in AS:
        if (r['utm_campaign'], r['utm_content']) in keys:
            s = sess[(name, r['day'])]
            for i, f in enumerate(F): s[i] += int(r[f])
odr = collections.defaultdict(lambda: [0, 0.0])
for r in D['u']['tableData']['rows']:
    for name, _, keys in AS:
        if (r['order_utm_campaign'], r['order_utm_content']) in keys:
            o = odr[(name, r['day'])]; o[0] += int(r['orders']); o[1] += float(r['gross_sales']) + float(r['discounts'])
out = []
pr = lambda *a: out.append(' '.join(str(x) for x in a))
WANT = sys.argv[1:] or [a[0] for a in AS]
for name in WANT:
    pr(f'\n■ {name}（日｜広告費｜1,000回見せる値段｜押す割合｜1人呼ぶ値段｜来訪｜カートに入れる割合｜決済画面→購入｜印つき注文｜来た100人の注文）')
    tot = [0.0] * 4; ts = [0] * 4; to = 0
    for d in DAYS:
        c, i, k, v = meta[(name, d)]; s = sess[(name, d)]; o = odr[(name, d)][0]
        if c == 0 and s[0] == 0: continue
        if d <= '2026-12-16':
            for j in range(4): tot[j] += meta[(name, d)][j]; ts[j] += s[j]
            to += o
        cpm = c / i * 1000 if i else 0; ctr = k / i if i else 0; cpc = c / k if k else 0
        pr(f"  {d[5:]}{'（途中）' if d == '2026-12-19' else ''}｜{c:,.0f}｜{cpm:,.0f}｜{ctr:.2%}｜{cpc:,.0f}円｜{s[0]}｜{s[1]/s[0]:.1%}｜{s[3]}/{s[2]}｜{o}｜{o/s[0]*100:.1f}" if s[0] else f"  {d[5:]}｜{c:,.0f}｜{cpm:,.0f}｜{ctr:.2%}｜{cpc:,.0f}円｜来訪0")
    if tot[1] and ts[0]:
        pr(f"  12/10〜16 合計｜{tot[0]:,.0f}｜{tot[0]/tot[1]*1000:,.0f}｜{tot[2]/tot[1]:.2%}｜{tot[0]/tot[2]:,.0f}円｜{ts[0]}｜{ts[1]/ts[0]:.1%}｜{ts[3]}/{ts[2]}｜{to}｜{to/ts[0]*100:.1f}")
open('adset_days_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
