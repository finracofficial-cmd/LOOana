# -*- coding: utf-8 -*-
# 12/22 16時台: 伸縮ガラスクリーナーのページに着いた人が買う割合は、その日のその地域の天気（雨・朝の冷え込み）で変わるか
import json, math, collections
A = json.load(open('shop_region_0921_1207_raw.json'))['rows']
G = json.load(open('shop_sessions_raw.json')); G = G.get('data', G)['gr']['tableData']['rows']
rows = [tuple(r) for r in A] + [(r['day'], r['session_region'], int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout'])) for r in G]
WX = json.load(open('weather_0921_1222.json'))['cities']
MAP = {}
for c, l in {'sapporo': 'Hokkaido', 'sendai': 'Aomori Iwate Miyagi Akita Yamagata Fukushima Niigata',
             'tokyo': 'Tokyo Kanagawa Saitama Chiba Ibaraki Tochigi Gunma Yamanashi Nagano Shizuoka',
             'nagoya': 'Aichi Gifu Mie Toyama Ishikawa Fukui', 'osaka': 'Osaka Kyoto Hyogo Nara Shiga Wakayama Tokushima Kagawa',
             'hiroshima': 'Hiroshima Okayama Yamaguchi Shimane Tottori Ehime Kochi',
             'fukuoka': 'Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima'}.items():
    for r in l.split(): MAP[r] = c
out = []
def p(*a): out.append(' '.join(str(x) for x in a))
un = collections.Counter(); use = []
for d, r, s, c, b in rows:
    k = MAP.get((r or '').replace('ō', 'o').replace('Ō', 'O').replace('-ken', '').replace(' Prefecture', ''))
    if not k: un[r] += s; continue
    if d == '2026-12-22': continue   # 途中
    use.append((d, k, s, c, b) + tuple(WX[k][d]))
p('地域に当てはめた来訪', sum(x[2] for x in use), '・当てはまらない来訪', sum(un.values()), un.most_common(6))
def z2(a, b):
    p0 = (a[1]+b[1])/(a[0]+b[0]); se = math.sqrt(p0*(1-p0)*(1/a[0]+1/b[0])); return (a[1]/a[0]-b[1]/b[0])/se
def grp(f, label, names, rng=('2026-09-21', '2026-12-21')):
    t = collections.OrderedDict((n, [0, 0, 0]) for n in names)
    for x in use:
        if not (rng[0] <= x[0] <= rng[1]): continue
        n = f(x)
        if n is None: continue
        t[n][0] += x[2]; t[n][1] += x[4]; t[n][2] += x[3]
    p(f"  {label}（{rng[0][5:]}〜{rng[1][5:]}）: " + '｜'.join(f"{n} 来訪 {v[0]:,}・カート {v[2]/max(1,v[0]):.1%}・買った {v[1]}・{100*v[1]/max(1,v[0]):.2f}件/100人" for n, v in t.items()))
    v = list(t.values())
    if len(v) >= 2 and v[0][0] and v[-1][0]: p(f"      最初 ↔ 最後の差 z {z2(v[0][:2], v[-1][:2]):+.1f}")
RNG = [('2026-09-21', '2026-12-21'), ('2026-09-21', '2026-10-18'), ('2026-10-19', '2026-11-15'), ('2026-11-16', '2026-12-21'), ('2026-11-30', '2026-12-21')]
# x: d,k,s,c,b,tmin,tmax,rain_mm,rain_h,sun,rh,dew
p('■ 雨の時間（その地域のその日）')
for r in RNG: grp(lambda x: '雨なし（1時間未満）' if x[8] < 1 else ('1〜5時間' if x[8] < 6 else '6時間以上'), '雨の時間', ['雨なし（1時間未満）', '1〜5時間', '6時間以上'], r)
p('■ 前の日の雨')
import datetime
def prev(x): 
    d = (datetime.date.fromisoformat(x[0])-datetime.timedelta(days=1)).isoformat(); return WX[x[1]].get(d)
for r in RNG: grp(lambda x: None if not prev(x) else ('前の日 雨なし' if prev(x)[3] < 1 else ('1〜5時間' if prev(x)[3] < 6 else '6時間以上')), '前の日の雨', ['前の日 雨なし', '1〜5時間', '6時間以上'], r)
p('■ 朝の冷え込み（最低気温）11/16 から')
for r in RNG[3:]: grp(lambda x: '3℃以下' if x[5] <= 3 else ('3〜7℃' if x[5] <= 7 else '7℃より上'), '最低気温', ['3℃以下', '3〜7℃', '7℃より上'], r)
# 日ごと（全国の来訪の重みで平均した雨の時間・最低気温）と買った割合の相関（11/16〜・週の割合で割る）
day = collections.OrderedDict()
for x in sorted(use):
    a = day.setdefault(x[0], [0, 0, 0, 0]); a[0] += x[2]; a[1] += x[4]; a[2] += x[8]*x[2]; a[3] += x[5]*x[2]
p('■ 12/04 からの日ごと（来た人の地域で重みづけした 雨の時間・最低気温）')
for d, a in day.items():
    if d >= '2026-12-04': p(f"  {d[5:]} 雨 {a[2]/a[0]:.1f}時間・最低 {a[3]/a[0]:.1f}℃・来訪 {a[0]}・買った {a[1]}（{100*a[1]/a[0]:.1f}件/100人）")
def corr(xs, ys):
    mx, my = sum(xs)/len(xs), sum(ys)/len(ys); sx = math.sqrt(sum((a-mx)**2 for a in xs)); sy = math.sqrt(sum((b-my)**2 for b in ys)); return sum((a-mx)*(b-my) for a, b in zip(xs, ys))/sx/sy
wk = collections.defaultdict(lambda: [0, 0])
for d, a in day.items(): w = datetime.date.fromisoformat(d).isocalendar()[1]; wk[w][0] += a[0]; wk[w][1] += a[1]
for s in ('2026-09-21', '2026-11-16'):
    ds = [d for d in day if d >= s and d != '2026-12-14']
    rel = [day[d][1]/day[d][0]/(wk[datetime.date.fromisoformat(d).isocalendar()[1]][1]/wk[datetime.date.fromisoformat(d).isocalendar()[1]][0]) for d in ds]
    p(f"  相関（{s[5:]}〜12/21・{len(ds)}日・週の割合で割った買う割合）: 雨の時間 {corr([day[d][2]/day[d][0] for d in ds], rel):+.2f}・最低気温 {corr([day[d][3]/day[d][0] for d in ds], rel):+.2f}（{2/math.sqrt(len(ds)):.2f} を超えなければ偶然の範囲）")
open('weather_1222.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
