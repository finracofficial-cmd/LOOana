# -*- coding: utf-8 -*-
"""悪かった夜を1時間ずつ: 12/10 18時〜12/11 12時、6/10 18時〜6/11 6時、9/10 18時〜9/11 6時。
カートに入れる割合（同じ時間の、同じ14日の他の日の合計の割合との比）と、Meta の1日ごとの1人あたりの表示回数。
入力: shop_hourly_rakuten_ss_jun_sep_raw.json・../h18/shop_hourly_1120_1212_h18_raw.json・meta_reach_daily_1127_1212_raw.json"""
import json, datetime
def load(rows):
    H = {}
    for r in rows:
        t = datetime.datetime.fromisoformat(r['hour'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)
        H[(t.date().isoformat(), t.hour)] = (int(r['sessions'] or 0), int(r['sessions_with_cart_additions'] or 0))
    return H
a = json.load(open('shop_hourly_rakuten_ss_jun_sep_raw.json'))['data']; b = json.load(open('../h18/shop_hourly_1120_1212_h18_raw.json'))['data']
H = {}; H.update(load(a['jun']['tableData']['rows'])); H.update(load(a['sep']['tableData']['rows'])); H.update(load(b['s']['tableData']['rows']))
out = []
def show(lbl, start, hours, pa, pb):
    pool = sorted({k[0] for k in H if pa <= k[0] <= pb})
    out.append(f'■ {lbl}（1時間ずつ。比＝同じ時間の {pa[5:]}〜{pb[5:]} の他の日を合わせた割合との比）')
    t = datetime.datetime.fromisoformat(start); row = []
    for i in range(hours):
        d, h = t.date().isoformat(), t.hour
        s, c = H.get((d, h), (0, 0))
        rs = sum(H.get((x, h), (0, 0))[0] for x in pool if x != d); rc = sum(H.get((x, h), (0, 0))[1] for x in pool if x != d)
        exp = s * rc / rs if rs else 0
        row.append(f'{d[5:]} {h:02d}時 来訪{s:>4} カート{c:>3}（見込み{exp:4.1f}）')
        t += datetime.timedelta(hours=1)
    for i in range(0, len(row), 3): out.append('  ' + '｜'.join(row[i:i + 3]))
show('楽天スーパーSALE 12月の終わり', '2026-12-10T18:00', 18, '2026-11-27', '2026-12-12')
show('楽天スーパーSALE 6月の終わり', '2026-06-10T18:00', 15, '2026-06-01', '2026-06-14')
show('楽天スーパーSALE 9月の終わり', '2026-09-10T18:00', 15, '2026-09-01', '2026-09-14')
m = json.load(open('meta_reach_daily_1127_1212_raw.json'))['data'].splitlines()[1:]
out.append('■ Meta の1日ごと: 1人あたりの表示回数（表示÷届いた人）・クリックあたりカート（Meta）')
for line in m:
    p = line.strip().split(','); out.append(f'  {p[0][5:]} 届いた人 {int(p[1]):>6}・1人あたり {int(p[2])/int(p[1]):.2f}回・カート÷クリック {int(p[5])/int(p[3]):.1%}')
open('hourly_detail_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
# Amazon ブラックフライデー（〜12/7 23:59）の終わりの夜も同じ形で
out2 = []
_save = out; out = out2
show('Amazon ブラックフライデーの終わり（〜12/7 23:59）', '2026-12-07T18:00', 15, '2026-11-27', '2026-12-12')
out = _save + out2
def tot(start, hours, pa, pb):
    pool = sorted({k[0] for k in H if pa <= k[0] <= pb}); t = datetime.datetime.fromisoformat(start); c = e = 0
    for i in range(hours):
        d, h = t.date().isoformat(), t.hour; s, cc = H.get((d, h), (0, 0))
        rs = sum(H.get((x, h), (0, 0))[0] for x in pool if x != d); rc = sum(H.get((x, h), (0, 0))[1] for x in pool if x != d)
        c += cc; e += s * rc / rs if rs else 0; t += datetime.timedelta(hours=1)
    return c, e
out.append('■ 夜（18〜翌1時台）のカート: 実際 ÷ 見込み')
for lbl, st0, pa, pb in [('楽天 6月の最終夜 6/10', '2026-06-10T18:00', '2026-06-01', '2026-06-14'), ('楽天 9月の最終夜 9/10', '2026-09-10T18:00', '2026-09-01', '2026-09-14'),
                         ('楽天 12月の最終夜 12/10', '2026-12-10T18:00', '2026-11-27', '2026-12-12'), ('Amazon BF の最終夜 12/7', '2026-12-07T18:00', '2026-11-27', '2026-12-12')]:
    c, e = tot(st0, 8, pa, pb); out.append(f'  {lbl:<20} カート {c}（見込み {e:.1f}・×{c/e:.2f}）')
c, e = tot('2026-12-11T02:00', 4, '2026-11-27', '2026-12-12'); out.append(f'  12/11 2〜5時台 カート {c}（見込み {e:.1f}・×{c/e:.2f}）')
c, e = tot('2026-12-11T06:00', 3, '2026-11-27', '2026-12-12'); out.append(f'  12/11 6〜8時台 カート {c}（見込み {e:.1f}・×{c/e:.2f}）')
open('hourly_detail_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out[-12:]))
