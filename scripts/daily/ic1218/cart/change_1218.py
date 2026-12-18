# 12/18 21時 続き: ナノガラス脱毛パッド・スマートノーズEMS美顔器 のページに iPhone で着いた人のカートを、
# 12/15 17:26（追従バーの③ 第3版＝口コミのタブ）の前後で比べる。時刻は UTC で返るので +9時間して読む。
import json, math, datetime
D = json.load(open('shop_hourly_nano_nose_raw.json'))['data']
def ptail_le(k, lam):
    s, t = 0.0, math.exp(-lam)
    for i in range(k + 1): s += t; t *= lam / (i + 1)
    return s
CH = datetime.datetime(2026, 12, 15, 8, 0)   # 17時台（UTC 08時台）は前にも後にも入れない
out = []
for key, name in (('nh', 'ナノガラス脱毛パッド'), ('sh', 'スマートノーズEMS美顔器')):
    b = [0, 0, 0]; a = [0, 0, 0]; days = {}
    for r in D[key]['tableData']['rows']:
        t = datetime.datetime.strptime(r['hour'], '%Y-%m-%dT%H:%M:%SZ')
        v = [int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout'])]
        jst = t + datetime.timedelta(hours=9)
        d = jst.strftime('%m/%d'); days.setdefault(d, [0, 0]); days[d][0] += v[0]; days[d][1] += v[1]
        if t < CH: tgt = b
        elif t > CH: tgt = a
        else: continue
        for i in range(3): tgt[i] += v[i]
    lam = a[0] * b[1] / b[0]
    out.append(f"■ {name}（iPhone で着いた人・全部の入口）")
    out.append(f"12/11 0時〜12/15 16時台: 来訪 {b[0]}・カート {b[1]}（{b[1]/b[0]:.1%}）・購入 {b[2]}")
    out.append(f"12/15 18時〜12/18 20時台: 来訪 {a[0]}・カート {a[1]}（{a[1]/a[0]:.1%}）・購入 {a[2]}（前の割合なら カート {lam:.1f}・この数以下 {ptail_le(a[1], lam):.2%}）")
    out.append('日ごと: ' + '・'.join(f"{d} {v[1]}/{v[0]}（{v[1]/v[0]:.1%}）" for d, v in sorted(days.items())))
open('change_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
