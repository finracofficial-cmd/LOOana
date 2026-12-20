# -*- coding: utf-8 -*-
"""12/21 ユーザー「実際あがったよね？この数日」: 12/19〜12/20（土日・セール前の価格の表示 12/18 23:35〜）の買う割合を、
同じ曜日（前の土日）と、何も変えていない週どうしのぶれと比べる。保存済みファイルだけ。"""
import json, csv, math, datetime
O = '/home/user/LOOana/scripts/daily/o1220/'
SES = {r[0]: [int(x) for x in r[1:]] for r in json.load(open(O + 'sess_daily_1004_1220.json'))['rows']}
ORD = {r['date']: int(r['orders']) for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_order_bands.csv'))}
ex = json.load(open(O + 'extras_1220_raw.json'))['data']; PAID = {}
for k in ('wk_sess', 'medium_day'):
    for r in ex[k]['tableData']['rows']:
        if r['utm_medium'] == 'paid': PAID[r['day']] = (int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout']))
def win(ds):
    s = sum(SES[d][0] for d in ds); c = sum(SES[d][1] for d in ds); ck = sum(SES[d][2] for d in ds); o = sum(ORD[d] for d in ds)
    ps = sum(PAID[d][0] for d in ds); pc = sum(PAID[d][1] for d in ds); pp = sum(PAID[d][2] for d in ds)
    return dict(s=s, c=c / s, ck=o / ck if ck else 0, o=o / s, ps=ps, pc=pc / ps, po=pp / ps, n=o)
def line(lab, ds):
    x = win(ds)
    return x, f"{lab}｜来訪 {x['s']:,}・注文 {x['n']}・カートに入れる {x['c']:.2%}・注文÷来訪 {x['o']:.2%}・決済画面→注文 {x['ck']:.1%}｜広告から来た人 カート {x['pc']:.2%}・買う {x['po']:.2%}"
out = ['# 買う割合の比べ（土日は土日どうし・平日は平日どうし）', '']
W = {'12/19〜20（土日・セール前の価格の表示のあと）': ['2026-12-19', '2026-12-20'],
     '12/12〜13（前の土日）': ['2026-12-12', '2026-12-13'], '12/05〜06（2週前の土日）': ['2026-12-05', '2026-12-06'],
     '11/28〜29（3週前の土日）': ['2026-11-28', '2026-11-29'], '12/15〜18（平日・安心の4項目のあと）': ['2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18'],
     '12/08〜11（前の平日）': ['2026-12-08', '2026-12-09', '2026-12-10', '2026-12-11'], '12/01〜04（2週前の平日）': ['2026-12-01', '2026-12-02', '2026-12-03', '2026-12-04']}
R = {}
for k, ds in W.items():
    x, l = line(k, ds); R[k] = x; out.append(l)
# 土日どうし: 12/19〜20 ↔ 前3回の土日の平均
a = R['12/19〜20（土日・セール前の価格の表示のあと）']; base = [R[k] for k in ('12/12〜13（前の土日）', '12/05〜06（2週前の土日）', '11/28〜29（3週前の土日）')]
p0 = sum(b['n'] for b in base) / sum(b['s'] for b in base); exp = p0 * a['s']; z = (a['n'] - exp) / math.sqrt(exp)
out.append('')
out.append(f"■ 土日どうし: 12/19〜20 の注文÷来訪 {a['o']:.2%} ↔ 前の3回の土日 {p0:.2%}（×{a['o']/p0:.2f}）＝前の割合なら {exp:.1f}件 → 実際 {a['n']}件（z {z:+.1f}）")
c0 = sum(b['c'] * b['s'] for b in base) / sum(b['s'] for b in base); ec = c0 * a['s']; zc = (a['c'] * a['s'] - ec) / math.sqrt(ec)
out.append(f"  カートに入れる割合 {a['c']:.2%} ↔ {c0:.2%}（×{a['c']/c0:.2f}・z {zc:+.1f}）")
# 何も変えていない土日どうしのぶれ（10/10〜12/13 の土日ペア）
pairs = []; d = datetime.date(2026, 10, 10)
while d <= datetime.date(2026, 12, 12):
    ds = [d.isoformat(), (d + datetime.timedelta(1)).isoformat()]
    if all(x in SES and x in ORD for x in ds): pairs.append(sum(ORD[x] for x in ds) / sum(SES[x][0] for x in ds))
    d += datetime.timedelta(7)
rat = [pairs[i + 1] / pairs[i] for i in range(len(pairs) - 1)]
out.append(f"  何も変えていない土日どうしの前の週比（10/10〜12/13・{len(rat)}回）: ×{min(rat):.2f}〜×{max(rat):.2f}・真ん中 ×{sorted(rat)[len(rat)//2]:.2f}")
open('cvr_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
