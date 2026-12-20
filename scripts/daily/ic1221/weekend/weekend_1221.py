# -*- coding: utf-8 -*-
"""12/21 ユーザー「土日って通常よりパフォーマンス良くなりがち？広告費消化増えるのはわかる。けどcvrどうなんだろ？
cvrは平日と一定だったらパフォーマンス変わらないってことだよね。土日の良さを基準に広告調整して平日月曜失敗したら嫌だな」
期間 10/05（月）〜12/20（日）の11週。除外: 祝日（10/12・11/03・11/23）と 12/14（Meta の障害で広告費が欠けた日）。
季節（11月→12月の下がり）を消すため、各指標を「その週（月〜日）の平均」で割ってから曜日ごとに平均する。
ぶれ＝週ごとの値の標準偏差 ÷ √週数（±2 で偶然の外）。入力は保存済みファイルだけ（新しい取得なし）。"""
import csv, json, math, collections, datetime, statistics as st
R = '/home/user/LOOana/'; O = R + 'scripts/daily/o1220/'
HOL = {'2026-10-12', '2026-11-03', '2026-11-23'}; BAD = {'2026-12-14'}
D0, D1 = datetime.date(2026, 10, 5), datetime.date(2026, 12, 20)
days = [(D0 + datetime.timedelta(i)).isoformat() for i in range((D1 - D0).days + 1)]
WD = ['月', '火', '水', '木', '金', '土', '日']
# 売上・広告費・原価（noise_band.py と同じ作り）
NET = collections.defaultdict(int); AD = collections.defaultdict(float)
for r in csv.DictReader(open(R + 'data/daily/daily_sales.csv')): NET[r['date']] += int(r['gross']) - int(r['disc'])
for r in csv.DictReader(open(R + 'data/daily/daily_ad.csv')): AD[r['date']] += float(r['cost'])
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
CO = collections.defaultdict(float)
for n in g['S']:
    for r in g['series'](n): CO[r['date']] += r['cost'] or 0
# 注文・来訪・クリック
ORD = {r['date']: int(r['orders']) for r in csv.DictReader(open(R + 'data/daily/daily_order_bands.csv'))}
SES = {r[0]: [int(x) for x in r[1:]] for r in json.load(open(O + 'sess_daily_1004_1220.json'))['rows']}
CLK = {}
for l in open(O + 'meta_acct_daily_1004_1220.txt'):
    if l.startswith('#') or not l.strip(): continue
    x = l.strip().split(','); CLK[x[0]] = int(x[4])
ex = json.load(open(O + 'extras_1220_raw.json'))['data']
PAID = {}
for k in ('wk_sess', 'medium_day'):
    for r in ex[k]['tableData']['rows']:
        if r['utm_medium'] == 'paid': PAID[r['day']] = (int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout']))
MET = {
    '広告費': lambda d: AD[d],
    '来訪': lambda d: SES[d][0],
    '注文': lambda d: ORD[d],
    '来た人の買う割合（注文÷来訪）': lambda d: ORD[d] / SES[d][0],
    '広告から来た人の買う割合': lambda d: PAID[d][2] / PAID[d][0],
    'カートに入れる割合': lambda d: SES[d][1] / SES[d][0],
    '1人呼ぶ値段（広告費÷クリック）': lambda d: AD[d] / CLK[d],
    '売上÷広告費': lambda d: NET[d] / AD[d],
    '倍率（粗利÷広告費）': lambda d: (NET[d] - CO[d]) / AD[d],
    '利益': lambda d: NET[d] - CO[d] - AD[d],
}
use = [d for d in days if d not in HOL and d not in BAD and AD.get(d) and d in SES and d in ORD and d in CLK and d in PAID]
wk = collections.defaultdict(list)
for d in use: wk[datetime.date.fromisoformat(d).isocalendar()[1]].append(d)
out = [f'# 曜日ごとの比べ（10/05〜12/20・{len(wk)}週・使った日 {len(use)}・除外 祝日 {sorted(HOL)}・Meta の障害 12/14）',
       '# 値＝その週の平均を 1.00 としたときの曜日ごとの平均（季節の下がりを消すため）。［］は ±2σ（週ごとのぶれ）。1.00 が［］の外なら偶然では起きにくい',
       '']
res = {}
for name, f in MET.items():
    by = collections.defaultdict(list)
    for w, ds in wk.items():
        if len(ds) < 6: continue
        m = st.mean(f(d) for d in ds)
        for d in ds: by[WD[datetime.date.fromisoformat(d).weekday()]].append(f(d) / m)
    row = []
    for w_ in WD:
        v = by[w_]; mu = st.mean(v); se = st.stdev(v) / math.sqrt(len(v))
        flag = '★' if abs(mu - 1) > 2 * se else ''
        row.append(f'{w_} {mu:.2f}{flag}［{mu - 2 * se:.2f}〜{mu + 2 * se:.2f}］n={len(v)}')
        res[(name, w_)] = (mu, se, len(v))
    out.append(f'■ {name}'); out.append('  ' + '  '.join(row[:4])); out.append('  ' + '  '.join(row[4:])); out.append('')
# 平日（月〜金）と週末（土日）をまとめた比べ
out.append('■ 平日（月〜金）↔ 週末（土日）の合計で（季節を消さない生の数字・同じ11週）')
agg = {'平日': collections.defaultdict(float), '週末': collections.defaultdict(float)}
for d in use:
    k = '週末' if datetime.date.fromisoformat(d).weekday() >= 5 else '平日'; a = agg[k]
    a['n'] += 1; a['ad'] += AD[d]; a['net'] += NET[d]; a['co'] += CO[d]; a['ses'] += SES[d][0]; a['ord'] += ORD[d]; a['clk'] += CLK[d]
    a['ps'] += PAID[d][0]; a['pc'] += PAID[d][2]; a['cart'] += SES[d][1]
for k, a in agg.items():
    out.append(f"  {k} {a['n']:.0f}日: 広告費/日 {a['ad']/a['n']:,.0f}・来訪/日 {a['ses']/a['n']:,.0f}・注文/日 {a['ord']/a['n']:.1f}・注文÷来訪 {a['ord']/a['ses']:.2%}・"
               f"広告から来た人 {a['pc']/a['ps']:.2%}・カート {a['cart']/a['ses']:.2%}・1人呼ぶ値段 {a['ad']/a['clk']:.0f}円・売上÷広告費 {a['net']/a['ad']:.2f}・倍率 {(a['net']-a['co'])/a['ad']:.3f}・利益/日 {(a['net']-a['co']-a['ad'])/a['n']:,.0f}")
p, q = agg['週末'], agg['平日']
r1, r2 = p['pc'] / p['ps'], q['pc'] / q['ps']; pp = (p['pc'] + q['pc']) / (p['ps'] + q['ps'])
z = (r1 - r2) / math.sqrt(pp * (1 - pp) * (1 / p['ps'] + 1 / q['ps']))
out.append(f'  広告から来た人の買う割合 週末 ÷ 平日 = {r1/r2:.3f}（数の少なさだけのぶれで z={z:+.1f}）')
out.append('')
# 日曜 → 月曜: その週の日曜と次の月曜の倍率
out.append('■ 日曜 → 次の月曜（倍率・売上÷広告費）')
pairs = []
for d in use:
    dd = datetime.date.fromisoformat(d)
    if dd.weekday() == 6:
        m = (dd + datetime.timedelta(1)).isoformat()
        if m in use:
            a, b = (NET[d] - CO[d]) / AD[d], (NET[m] - CO[m]) / AD[m]; pairs.append((d, a, b))
            out.append(f'  {d} 日 {a:.2f} → 月 {b:.2f}（{b/a:.2f}倍）・売上÷広告費 {NET[d]/AD[d]:.2f} → {NET[m]/AD[m]:.2f}')
out.append(f'  {len(pairs)}組: 月が日より低い {sum(b < a for _, a, b in pairs)}組・月÷日 の真ん中 {st.median(b / a for _, a, b in pairs):.2f}')
open('weekend_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
