# -*- coding: utf-8 -*-
"""12/11 12時台 ユーザー「うーん、なんでだ？？機能は問題ないはず」。
カートに入れる割合が 12/10 18時台から低い件を、ブラウザ・入口・人かボットか・Meta 側のカート・年代で分ける。
窓: 今＝12/10 18時〜12/11 11時台（11時台は途中）／ふだん＝同じ時間の窓（D 18時〜D+1 11時台）の D=12/03〜12/09"""
import json, csv, io, math, collections
S = json.load(open('shop_sess_split_raw.json'))['data']
out = []
def pr(s=''): print(s); out.append(s)
def pois_le(k, lam): return sum(math.exp(-lam + i * math.log(lam) - math.lgamma(i + 1)) for i in range(int(k) + 1))
NOW_E, NOW_M = '2026-12-10', '2026-12-11'
def win(d_eve, part):  # 夜の部は day=D、朝の部は day=D+1
    return 'now' if (part == 'e' and d_eve == NOW_E) or (part == 'm' and d_eve == NOW_M) else 'base'
def agg(keys):
    A = collections.defaultdict(lambda: [0, 0, 0])
    for nm, part in (('be', 'e'), ('bm', 'm'), ('re', 'e'), ('rm', 'm')):
        if nm[0] != keys[0]: continue
        for r in S[nm]['tableData']['rows']:
            w = win(r['day'], part)
            if part == 'm' and r['day'] == '2026-12-04' and False: pass
            k = (w,) + tuple(r[x] or '(なし)' for x in keys[1:])
            x = A[k]; x[0] += int(r['sessions']); x[1] += int(r['sessions_with_cart_additions']); x[2] += int(r['sessions_that_completed_checkout'])
    return A
def table(title, A, minn=60):
    pr(title)
    groups = sorted({k[1:] for k in A}, key=lambda g: -A[('now',) + g][0] - A[('base',) + g][0])
    tn = [sum(v[i] for k, v in A.items() if k[0] == 'now') for i in range(3)]
    tb = [sum(v[i] for k, v in A.items() if k[0] == 'base') for i in range(3)]
    pr(f"  全体: 今 来訪 {tn[0]}・カート {tn[1]}（{tn[1]/tn[0]:.1%}）・購入 {tn[2]}｜ふだん（7回の平均）来訪 {tb[0]/7:.0f}・カート {tb[1]/tb[0]:.1%}・購入 {tb[2]/tb[0]:.2%}")
    for g in groups:
        n = A.get(('now',) + g, [0, 0, 0]); b = A.get(('base',) + g, [0, 0, 0])
        if n[0] + b[0] / 7 < minn: continue
        pc = b[1] / b[0] if b[0] else 0; lam = n[0] * pc
        p = pois_le(n[1], lam) if lam > 0 else 1
        pr(f"  {'・'.join(g)}: 今 来訪 {n[0]}（ふだん {b[0]/7:.0f}）・カート {n[1]}（{n[1]/max(1,n[0]):.1%}｜ふだん {pc:.1%}・見込み {lam:.1f}・この数以下 {p:.1%}）・購入 {n[2]}（{n[2]/max(1,n[0]):.2%}｜ふだん {b[2]/max(1,b[0]):.2%}）")
table('■ ブラウザ・人かボット別（Shopify）', agg(('b', 'session_device_browser', 'human_or_bot_session')))
table('■ 入口・着いたページ別（Shopify）', agg(('r', 'referrer_source', 'landing_page_type')))
# Meta 側のカート（ピクセル）
M = json.load(open('meta_hourly_atc_1203_1211_raw.json'))['data']['data'].split('\n')[1:]
mw = collections.defaultdict(lambda: [0, 0, 0])
import datetime
for l in M:
    if not l.strip(): continue
    d, h, cl, atc, pur = next(csv.reader(io.StringIO(l.strip())))
    hh = int(h[:2]); dt = datetime.date.fromisoformat(d)
    if hh >= 18: d_eve = dt
    elif hh <= 11: d_eve = dt - datetime.timedelta(days=1)
    else: continue
    if not ('2026-12-03' <= d_eve.isoformat() <= '2026-12-10'): continue
    w = 'now' if d_eve.isoformat() == '2026-12-10' else 'base'
    if hh == 11 and d == '2026-12-11': continue  # 11時台は途中なので両方から外す
    if hh == 11: continue
    x = mw[w]; x[0] += int(cl or 0); x[1] += int(atc or 0 if atc != 'null' else 0); x[2] += int(pur if pur not in ('', 'null') else 0)
n, b = mw['now'], mw['base']
pc = b[1] / b[0]; lam = n[0] * pc
pr('■ Meta 側のカート（ピクセル・18時〜翌10時台・11時台は除く）')
pr(f"  今: クリック {n[0]}・カート {n[1]}（{n[1]/n[0]:.1%}）・購入 {n[2]}｜ふだん（7回）クリック {b[0]/7:.0f}・カート {pc:.1%}・購入 {b[2]/b[0]:.2%}｜カートの見込み {lam:.1f}・この数以下 {pois_le(n[1], lam):.2%}")
# 年代（日ごと・Meta）
A = json.load(open('meta_age_atc_1203_1211_raw.json'))['data']['data'].split('\n')[1:]
ag = collections.defaultdict(lambda: [0, 0, 0])
for l in A:
    if not l.strip(): continue
    d, age, cost, cl, atc = next(csv.reader(io.StringIO(l.strip())))
    if age == 'Unknown': continue
    grp = '45歳以上' if age in ('45-54', '55-64', '65+') else '44歳以下'
    w = d
    x = ag[(w, grp)]; x[0] += float(cost or 0); x[1] += int(cl if cl not in ('', 'null') else 0); x[2] += int(atc if atc not in ('', 'null') else 0)
pr('■ 年代別（Meta・日ごと・12/11 は 0時〜12時台の途中）: 広告費の割合｜クリックあたりのカート')
for d in sorted({k[0] for k in ag}):
    o, y = ag[(d, '45歳以上')], ag[(d, '44歳以下')]
    pr(f"  {d[5:]}: 45歳以上 広告費 {o[0]/(o[0]+y[0]):.0%}・カート {o[2]}/{o[1]}＝{o[2]/o[1]:.1%}｜44歳以下 {y[2]}/{y[1]}＝{y[2]/y[1]:.1%}")
open('cartwhy_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
