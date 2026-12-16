# -*- coding: utf-8 -*-
"""12/16 18時台 ユーザー「気候とか世の中とかの影響ってあんの？」
13〜17時台のカートに入れる割合を、地域（寒かった関東・東北・北海道 ↔ 暖かかった東海〜九州）とブラウザ（Instagram・Facebook のアプリ内など）で分けて、12/02〜12/15 の同じ時間と比べる。"""
import json, math
d = json.load(open('region_browser_raw.json'))['data']
def rows(k): return d[k]['tableData']['rows']
COLD = {'Tokyo','Kanagawa','Saitama','Chiba','Tochigi','Ibaraki','Gunma','Hokkaido','Aomori','Iwate','Miyagi','Akita','Yamagata','Fukushima'}
WARM = {'Aichi','Gifu','Mie','Shizuoka','Osaka','Kyoto','Hyōgo','Nara','Shiga','Wakayama','Okayama','Hiroshima','Yamaguchi','Tottori','Shimane','Tokushima','Kagawa','Ehime','Kochi','Fukuoka','Saga','Nagasaki','Kumamoto','Oita','Miyazaki','Kagoshima','Okinawa'}
def grp(rs, key, f):
    s = c = 0
    for r in rs:
        if f(r[key]): s += int(r['sessions']); c += int(r['sessions_with_cart_additions'])
    return s, c
def pcdf(k, lam): return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k + 1))
out = ['■ 13〜17時台 カートに入れる割合: 今日 12/16 ↔ 12/02〜12/15 の同じ時間']
for lab, f in (('寒かった地域（関東・東北・北海道）', lambda x: x in COLD), ('暖かかった地域（東海〜九州・沖縄）', lambda x: x in WARM), ('地域不明', lambda x: x is None)):
    ts, tc = grp(rows('rg'), 'session_region', f); ps, pc = grp(rows('rgp'), 'session_region', f); e = ts * pc / ps
    out.append(f"- {lab}: 今日 {tc}/{ts}（{tc/ts:.1%}）↔ 過去 {pc/ps:.1%}・見込み {e:.1f} → この数以下 {pcdf(tc, e):.1%}")
for lab, f in (('Instagram のアプリ内', lambda x: x == 'Instagram'), ('Facebook のアプリ内', lambda x: x == 'Facebook'), ('Safari・Chrome など', lambda x: x not in ('Instagram', 'Facebook', 'Spider'))):
    ts, tc = grp(rows('bw'), 'session_device_browser', f); ps, pc = grp(rows('bwp'), 'session_device_browser', f); e = ts * pc / ps
    out.append(f"- {lab}: 今日 {tc}/{ts}（{tc/ts:.1%}）↔ 過去 {pc/ps:.1%}・見込み {e:.1f} → この数以下 {pcdf(tc, e):.1%}")
open('region_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
