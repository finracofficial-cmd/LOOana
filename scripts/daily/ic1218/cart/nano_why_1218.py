# 12/18 21時 続き: ナノガラス脱毛パッドのページだけが下がった中身。
# ①広告ごと（今の広告A・冬テスト・カタログ）②滞在の長さ ③寒い地域と暖かい地域
import json, math
def ptail_le(k, lam):
    s, t = 0.0, math.exp(-lam)
    for i in range(k + 1): s += t; t *= lam / (i + 1)
    return s
D = json.load(open('shop_nano_dwell_raw.json'))['data']
out = []
AD = {'6982375685008': 'ナノガラス脱毛パッド２ 今の広告A', '52591064841012': 'ナノガラス脱毛パッド２冬テスト', 'Facebook_UA': 'カタログ全部（テスト）', None: '広告の印なし'}
agg = {}
for r in D['nu']['tableData']['rows']:
    k = r['utm_content']
    if k not in AD: continue
    s, c = int(r['sessions']), int(r['sessions_with_cart_additions'])
    dur = float(r['average_session_duration'])
    agg.setdefault(k, {})[r['day']] = (s, c, dur)
out.append('■ 広告ごと（ナノガラス脱毛パッドのページに着いた人・来訪｜カート）')
for k, name in AD.items():
    d = agg.get(k, {})
    def win(lo, hi):
        x = [v for day, v in d.items() if lo <= day <= hi]
        s = sum(v[0] for v in x); c = sum(v[1] for v in x)
        dur = sum(v[0] * v[2] for v in x) / s if s else 0
        return s, c, dur
    b = win('2026-12-08', '2026-12-13'); a = win('2026-12-16', '2026-12-18')
    lam = a[0] * b[1] / b[0] if b[0] else 0
    out.append(f"{name}: 12/08〜12/13 {b[0]}｜{b[1]}（{(b[1]/b[0] if b[0] else 0):.1%}・平均の滞在 {b[2]:.0f}秒）→ 12/16〜12/18 {a[0]}｜{a[1]}（{(a[1]/a[0] if a[0] else 0):.1%}・{a[2]:.0f}秒）"
               f"（見込み {lam:.1f}・この数以下 {ptail_le(a[1], lam):.1%}）")
    out.append('　日ごと: ' + '・'.join(f"{day[5:]} {v[1]}/{v[0]}" for day, v in sorted(d.items())))
out.append('\n■ 平均の滞在（iPhone）ナノガラス脱毛パッドのページ ↔ ほかのページ（広告から来た人）')
nd = {r['day']: r for r in D['nd']['tableData']['rows']}; gd = {r['day']: r for r in D['gd']['tableData']['rows']}
for day in sorted(nd):
    n, g = nd[day], gd[day]
    out.append(f"{day[5:]} ナノガラス脱毛パッド {float(n['average_session_duration']):.0f}秒・すぐ帰った {float(n['bounce_rate']):.0%}｜ほかのページ {float(g['average_session_duration']):.0f}秒・{float(g['bounce_rate']):.0%}")
R = json.load(open('shop_nano_region_raw.json'))['data']
COLD = {'Tokyo','Kanagawa','Saitama','Chiba','Tochigi','Ibaraki','Gunma','Hokkaido','Aomori','Iwate','Miyagi','Akita','Yamagata','Fukushima','Niigata','Nagano','Toyama','Ishikawa','Fukui','Yamanashi'}
WARM = {'Aichi','Gifu','Mie','Shizuoka','Osaka','Kyoto','Hyōgo','Nara','Shiga','Wakayama','Okayama','Hiroshima','Yamaguchi','Tottori','Shimane','Tokushima','Kagawa','Ehime','Kochi','Fukuoka','Saga','Nagasaki','Kumamoto','Oita','Miyazaki','Kagoshima','Okinawa'}
out.append('\n■ 地域（ナノガラス脱毛パッドのページ・12/08〜12/15 → 12/16〜12/18）')
for lab, S in (('関東・東北・北海道・北陸・甲信', COLD), ('東海〜九州・沖縄', WARM)):
    def w(a):
        x = [r for r in R[a]['tableData']['rows'] if r['session_region'] in S]
        return sum(int(r['sessions']) for r in x), sum(int(r['sessions_with_cart_additions']) for r in x)
    b, a = w('rb'), w('ra'); lam = a[0] * b[1] / b[0]
    out.append(f"{lab}: {b[0]}｜{b[1]}（{b[1]/b[0]:.1%}）→ {a[0]}｜{a[1]}（{a[1]/a[0]:.1%}・見込み {lam:.1f}・この数以下 {ptail_le(a[1], lam):.1%}）")
open('nano_why_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
