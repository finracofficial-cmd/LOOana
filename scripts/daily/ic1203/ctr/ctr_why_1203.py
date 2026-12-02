# -*- coding: utf-8 -*-
"""12/03 ユーザー「クリック率はなぜ下がった？偶然の範囲？」
① 偶然か: 広告ごとに「直近3日のクリック ÷（直近3日の表示 × その広告の前7日のクリック率）」を足し合わせた比（＝同じ広告どうしの3日 ↔ 前7日）を、
   終わりの日を 11/05〜12/02 でずらして並べ、12/02 終わり（11/30〜12/02）がどの位置かを見る（o1202/ad_level_1026_1202.txt）
② どこで下がったか: 同じキャンペーンの中で 配置・性別×年代 の割合が変わった分と、同じ区分の中で下がった分に分ける（11/23〜29 ↔ 11/30〜12/02）
③ 動画: 3秒まで見た÷表示（出だし）と クリック÷3秒まで見た（見た人が押すか）を広告ごとに（11/23〜29 ↔ 11/30〜12/02）
数字はすべて data_query の取得結果（*_raw.json・ad_level）から読む"""
import json, collections, datetime, math, statistics as st
def rows(f):
    d = json.load(open(f))['data']['data']; head, *body = d.split('\n')
    cols = head[head.index('{') + 1:head.index('}')].split(',')
    out = []
    for l in body:
        p = l.strip().split(',')
        if len(p) != len(cols): continue
        out.append({c: (None if v == 'null' else v) for c, v in zip(cols, p)})
    return out
num = lambda v: 0 if v in (None, '') else float(v)
day = lambda s: datetime.date.fromisoformat(s)
# ---------- ① 3日 ↔ 前7日（同じ広告）の比を、終わりの日をずらして ----------
AD = collections.defaultdict(lambda: [0, 0])   # (camp,adset,ad,date) -> imp,clk
for l in open('../../o1202/ad_level_1026_1202.txt'):
    if l[0] == '#': continue
    d, c, a, ad, cost, imp, clk = l.strip().split(',')
    AD[(c, a, ad, d)][0] += int(imp); AD[(c, a, ad, d)][1] += int(clk)
ADS = {k[:3] for k in AD}
def window(end, n, back=0):
    e = day(end) - datetime.timedelta(back); return [(e - datetime.timedelta(i)).isoformat() for i in range(n)][::-1]
def ratio(end):
    r3 = window(end, 3); p7 = window(end, 7, 3)
    obs = exp = 0; n = 0
    for k in ADS:
        i0 = sum(AD[k + (d,)][0] for d in p7); c0 = sum(AD[k + (d,)][1] for d in p7)
        i1 = sum(AD[k + (d,)][0] for d in r3); c1 = sum(AD[k + (d,)][1] for d in r3)
        if c0 < 100 or c1 < 50 or not i1: continue   # moves1203 / ctr_common と同じ条件
        obs += c1; exp += i1 * c0 / i0; n += 1
    return obs / exp, n, obs, exp
ends = [d.isoformat() for d in (day('2026-11-05') + datetime.timedelta(i) for i in range(28))]
R = {e: ratio(e) for e in ends}
print('① 同じ広告の「直近3日 ÷ 前7日」のクリック率の比（クリック数の重み・前のクリック100以上・後50以上の広告）')
for e in ends:
    r, n, o, x = R[e]; print(f'  {e[5:]} 終わり: {r:.3f}（{r-1:+.1%}・広告{n}本・クリック {o:,.0f} ↔ 見込み {x:,.0f}）')
vals = [R[e][0] for e in ends[:-1]]
cur = R[ends[-1]][0]
lo = sum(v <= cur for v in vals)
print(f'  12/02 終わり {cur:.3f} は、それまでの {len(vals)}回（11/05〜12/01 終わり・重なりあり）のうち 同じか低い {lo}回｜中央値 {st.median(vals):.3f}・最小 {min(vals):.3f}・最大 {max(vals):.3f}')
print(f'  （クリック数だけから見た偶然のぶれ ±2σ は ±{2/math.sqrt(R[ends[-1]][2]):.1%}。日ごとのぶれはそれより大きいので、上の並びで判断する）')
# 1日ごと（同じ広告・前7日の比）
print('  1日ずつ（その日 ÷ その前の7日・同じ広告）: ', end='')
def ratio1(dd):
    p7 = window(dd, 7, 1); obs = exp = 0
    for k in ADS:
        i0 = sum(AD[k + (d,)][0] for d in p7); c0 = sum(AD[k + (d,)][1] for d in p7)
        i1, c1 = AD[k + (dd,)]
        if c0 < 100 or not i1: continue
        obs += c1; exp += i1 * c0 / i0
    return obs / exp
print('・'.join(f'{d[5:]} {ratio1(d)-1:+.0%}' for d in ends[-10:]))
# ---------- ② 配置・性別×年代 ----------
def split(fb, fa, key, lab):
    B = collections.defaultdict(lambda: [0, 0]); A = collections.defaultdict(lambda: [0, 0])
    for f, T in ((fb, B), (fa, A)):
        for r in rows(f):
            T[(r['adcampaign_name'], key(r))][0] += num(r['impressions']); T[(r['adcampaign_name'], key(r))][1] += num(r['link_clicks'])
    camps = {c for c, _ in A} & {c for c, _ in B}
    camps = {c for c in camps if sum(v[1] for (cc, _), v in B.items() if cc == c) >= 100 and sum(v[1] for (cc, _), v in A.items() if cc == c) >= 50}
    cb = {c: sum(v[1] for (cc, _), v in B.items() if cc == c) / sum(v[0] for (cc, _), v in B.items() if cc == c) for c in camps}
    act = sum(v[1] for (c, _), v in A.items() if c in camps)
    e_camp = sum(v[0] * cb[c] for (c, _), v in A.items() if c in camps)          # キャンペーンの前のクリック率のまま
    e_cell = sum(v[0] * (B[(c, s)][1] / B[(c, s)][0] if B[(c, s)][0] >= 300 else cb[c]) for (c, s), v in A.items() if c in camps)   # 区分ごとの前のクリック率のまま（前の表示300未満の区分はキャンペーンの値）
    print(f'\n② {lab}（11/23〜29 ↔ 11/30〜12/02・両方にある {len(camps)}キャンペーン）')
    print(f'  同じキャンペーンの中の変化 {act/e_camp-1:+.1%} ＝ {lab}の割合が変わった分 {e_cell/e_camp-1:+.1%} × 同じ{lab}の中で下がった分 {act/e_cell-1:+.1%}')
    seg = collections.defaultdict(lambda: [0, 0, 0, 0, 0])   # 表示前, クリック前, 表示後, クリック後, 見込み
    for (c, s), v in B.items():
        if c in camps: seg[s][0] += v[0]; seg[s][1] += v[1]
    for (c, s), v in A.items():
        if c in camps:
            seg[s][2] += v[0]; seg[s][3] += v[1]; seg[s][4] += v[0] * (B[(c, s)][1] / B[(c, s)][0] if B[(c, s)][0] >= 300 else cb[c])
    tb = sum(v[0] for v in seg.values()); ta = sum(v[2] for v in seg.values())
    for s, v in sorted(seg.items(), key=lambda x: -x[1][2]):
        if v[2] < ta * 0.02: continue
        ch = v[3] / v[4] - 1 if v[4] else 0; band = 2 * math.sqrt(1 / max(v[3], 1) + 1 / max(v[1], 1))
        print(f'  {s}: 表示の割合 {v[0]/tb:.1%} → {v[2]/ta:.1%}｜クリック率 {v[1]/v[0]:.2%} → {v[3]/v[2]:.2%}｜同じキャンペーンでそろえた変化 {ch:+.0%}（ぶれ±{band:.0%}）')
split('placement_1123_1129_raw.json', 'placement_1130_1202_raw.json', lambda r: f"{r['publisher_platform']}/{r['platform_position']}", '配置')
split('agegender_1123_1129_raw.json', 'agegender_1130_1202_raw.json', lambda r: f"{r['Gender'] if 'Gender' in r else r['gender']} {r['Age'] if 'Age' in r else r['age']}", '性別×年代')
# ---------- ③ 動画: 出だしと、見た人が押すか ----------
V = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])   # 表示前, 3秒前, クリック前, 表示後, 3秒後, クリック後
for r in rows('ad_video_1123_1202_raw.json'):
    k = f"{r['adcampaign_name']} {r['adset_name'].replace(r['adcampaign_name'], '').strip() or ''} {r['ad_name']}".replace('  ', ' ')
    i = 0 if r['date'] <= '2026-11-29' else 3
    V[k][i] += num(r['impressions']); V[k][i + 1] += num(r['action_video_view']); V[k][i + 2] += num(r['link_clicks'])
print('\n③ 動画（11/23〜29 → 11/30〜12/02・前のクリック100以上・後50以上の広告。カタログは画像なので除く）: 3秒まで見た÷表示｜クリック÷3秒まで見た｜クリック率')
T = [0] * 6; E1 = E2 = 0
for k, v in sorted(V.items(), key=lambda x: -x[1][3]):
    if v[2] < 100 or v[5] < 50 or 'カタログ' in k: continue
    T = [a + b for a, b in zip(T, v)]
    E1 += v[3] * v[1] / v[0]          # 出だしが前のままなら 3秒まで見る数
    print(f'  {k}: {v[1]/v[0]:.1%} → {v[4]/v[3]:.1%}（{v[4]/v[3]/(v[1]/v[0])-1:+.0%}）｜{v[2]/v[1]:.2%} → {v[5]/v[4]:.2%}（{v[5]/v[4]/(v[2]/v[1])-1:+.0%}）｜{v[2]/v[0]:.2%} → {v[5]/v[3]:.2%}（{v[5]/v[3]/(v[2]/v[0])-1:+.0%}）')
# 合計（後の表示の割合でそろえる）
hook = sum(v[3] * v[1] / v[0] for k, v in V.items() if v[2] >= 100 and v[5] >= 50 and 'カタログ' not in k)
clkv = sum(v[3] * v[2] / v[0] for k, v in V.items() if v[2] >= 100 and v[5] >= 50 and 'カタログ' not in k)
print(f'  合計（後の表示でそろえた）: 3秒まで見た 見込み {hook:,.0f} → 実際 {T[4]:,.0f}（{T[4]/hook-1:+.1%}）｜クリック 見込み {clkv:,.0f} → 実際 {T[5]:,.0f}（{T[5]/clkv-1:+.1%}）＝ 見た人が押す割合 {T[5]/clkv/(T[4]/hook)-1:+.1%}')
