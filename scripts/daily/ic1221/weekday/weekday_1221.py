# -*- coding: utf-8 -*-
"""12/21 10時台 ユーザー「平日だとやっぱＣＶＲいまよわいとおもってる」:
平日（月〜金・祝日と 12/14 を除く）の買う割合を週ごとに並べ、直近の平日が前より低いか・土日との差が広がったかを見る。保存済みファイルだけ。"""
import json, csv, math, datetime, collections
O = '/home/user/LOOana/scripts/daily/o1220/'
SES = {r[0]: [int(x) for x in r[1:]] for r in json.load(open(O + 'sess_daily_1004_1220.json'))['rows']}
ORD = {r['date']: int(r['orders']) for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_order_bands.csv'))}
ex = json.load(open(O + 'extras_1220_raw.json'))['data']; PAID = {}
for k in ('wk_sess', 'medium_day'):
    for r in ex[k]['tableData']['rows']:
        if r['utm_medium'] == 'paid': PAID[r['day']] = (int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout']))
HOL = {'2026-10-12', '2026-11-03', '2026-11-23', '2026-12-14'}
def agg(ds):
    ds = [d for d in ds if d in SES and d in ORD]
    s = sum(SES[d][0] for d in ds); c = sum(SES[d][1] for d in ds); ck = sum(SES[d][2] for d in ds); o = sum(ORD[d] for d in ds)
    pd = [d for d in ds if d in PAID]
    ps = sum(PAID[d][0] for d in pd); pp = sum(PAID[d][2] for d in pd)
    return dict(n=len(ds), s=s, c=c, o=o, ck=ck, ps=ps, pp=pp, pdn=len(pd))
out = ['# 平日（月〜金・祝日と 12/14 を除く）の買う割合を週ごとに', '週の始まり｜平日の日数｜来訪/日｜注文/日｜カートに入れる｜注文÷来訪｜決済画面→注文｜広告から来た人の買う割合｜同じ週の土日の注文÷来訪｜平日÷土日']
start = datetime.date(2026, 10, 5); weeks = []
while start <= datetime.date(2026, 12, 14):
    wd = [(start + datetime.timedelta(i)).isoformat() for i in range(5)]
    wd = [d for d in wd if d not in HOL and d <= '2026-12-20']
    we = [(start + datetime.timedelta(i)).isoformat() for i in (5, 6)]
    a = agg(wd); b = agg(we)
    if a['n']:
        pr = f"{a['pp']/a['ps']:.2%}" if a['ps'] else '—'
        wo = b['o'] / b['s'] if b['s'] else None
        out.append(f"{start:%m/%d}｜{a['n']}｜{a['s']/a['n']:,.0f}｜{a['o']/a['n']:.1f}｜{a['c']/a['s']:.2%}｜{a['o']/a['s']:.2%}｜{a['o']/a['ck']:.1%}｜{pr}｜"
                   + (f"{wo:.2%}｜×{(a['o']/a['s'])/wo:.2f}" if wo else '—｜—'))
        weeks.append((start, a, b))
    start += datetime.timedelta(7)
# 直近の平日 12/15〜18 ↔ 前の平日（10/05〜12/11 の平日全部・その前4週）
last = agg(['2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18'])
def cmp(lab, ds):
    b = agg(ds); p = b['o'] / b['s']; e = p * last['s']; z = (last['o'] - e) / math.sqrt(e)
    pc = b['c'] / b['s']; ec = pc * last['s']; zc = (last['c'] - ec) / math.sqrt(ec)
    pp = b['pp'] / b['ps'] if b['ps'] else None
    out.append(f"{lab}｜注文÷来訪 {p:.2%} → 12/15〜18 {last['o']/last['s']:.2%}（×{(last['o']/last['s'])/p:.2f}・前の割合なら {e:.1f}件 → {last['o']}件・z {z:+.1f}）"
               f"｜カート {pc:.2%} → {last['c']/last['s']:.2%}（z {zc:+.1f}）"
               + (f"｜広告から来た人 {pp:.2%} → {last['pp']/last['ps']:.2%}" if pp else ''))
out += ['', '■ 直近の平日（12/15〜18）を前の平日と比べる（数の少なさだけの z）']
def wds(a, b):
    d = datetime.date.fromisoformat(a); r = []
    while d.isoformat() <= b:
        if d.weekday() < 5 and d.isoformat() not in HOL: r.append(d.isoformat())
        d += datetime.timedelta(1)
    return r
cmp('前の平日 12/08〜11', wds('2026-12-08', '2026-12-11'))
cmp('その前4週の平日 11/10〜12/11', wds('2026-11-10', '2026-12-11'))
cmp('10/05〜12/11 の平日全部', wds('2026-10-05', '2026-12-11'))
# 週ごとの平日の注文÷来訪のぶれ（何も変えていない週どうしの前週比）
rates = [a['o'] / a['s'] for _, a, _ in weeks]
rat = [rates[i + 1] / rates[i] for i in range(len(rates) - 1)]
rs = sorted(rat)
out.append(f"  平日の注文÷来訪の前週比（{len(rat)}回）: 最小 ×{rs[0]:.2f}・真ん中 ×{rs[len(rs)//2]:.2f}・最大 ×{rs[-1]:.2f}")
mean = sum(rates[:-1]) / len(rates[:-1]); sd = math.sqrt(sum((x - mean) ** 2 for x in rates[:-1]) / (len(rates) - 2))
out.append(f"  10/05〜12/08 の週の平日の注文÷来訪: 平均 {mean:.2%}・週ごとの標準偏差 {sd:.2%} → 12/15 の週 {rates[-1]:.2%}（{(rates[-1]-mean)/sd:+.1f}σ）")
# 曜日ごと（10/05〜12/18・祝日と 12/14 を除く）: その週の平均で割った指数
dow = collections.defaultdict(list); start = datetime.date(2026, 10, 5)
while start <= datetime.date(2026, 12, 14):
    ds = [(start + datetime.timedelta(i)).isoformat() for i in range(7)]
    ds = [d for d in ds if d not in HOL and d in SES and d in ORD]
    if len(ds) >= 6:
        w = sum(ORD[d] for d in ds) / sum(SES[d][0] for d in ds)
        for d in ds: dow[datetime.date.fromisoformat(d).weekday()].append((ORD[d] / SES[d][0]) / w)
    start += datetime.timedelta(7)
out += ['', '■ 曜日ごとの注文÷来訪（その週の平均＝1・10/05〜12/20 の11週）']
for k in range(7):
    v = dow[k]; m = sum(v) / len(v); s = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)) / math.sqrt(len(v))
    out.append(f"  {'月火水木金土日'[k]}: ×{m:.2f}（±{2*s:.2f}・{len(v)}回）")
open('weekday_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
