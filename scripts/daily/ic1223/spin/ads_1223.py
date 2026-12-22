# -*- coding: utf-8 -*-
"""12/23 00時台 ユーザー「ガラスクリーナー主はひとつによせなくていい？cとか／インソールはcていししてみる？」
広告ごとの通算（保存済みの daily_ad_video・daily_utm_content だけ・印つきの注文）。粗利は 売上 × その商品の7日の粗利率（目安）。"""
import csv, collections, math
R = '/home/user/LOOana/data/daily/'
V = [r for r in csv.DictReader(open(R + 'daily_ad_video.csv', encoding='utf-8'))]
U = [r for r in csv.DictReader(open(R + 'daily_utm_content.csv', encoding='utf-8'))]
f = lambda v: float(v or 0)
ge = lambda k, m: 1 - sum(math.exp(-m) * m ** i / math.factorial(i) for i in range(int(k)))
out = []; P = out.append
def ad(name, aid, a, b, cost):
    v = [r for r in V if r['ad_id'] == aid and a <= r['date'] <= b]; u = [r for r in U if r['utm_content'] == aid and a <= r['date'] <= b]
    c, i, k, s = (sum(f(r[x]) for r in v) for x in ('cost', 'imp', 'link_clicks', 'video_3s'))
    o = sum(f(r['orders']) for r in u); g = sum(f(r['gross']) - abs(f(r['disc'])) for r in u)
    gp = g * cost   # cost＝その商品の7日の粗利率（ad_1223.py と同じ置き方）
    P(f"{name}｜{a[5:]}〜{b[5:]}｜費 {c:,.0f}・{k:.0f}クリック・1人 {c/k if k else 0:,.0f}円（±2σ {c/(k+2*k**.5) if k else 0:,.0f}〜{(c/(k-2*k**.5)) if k>4 else 0:,.0f}）・見せる値段 {c/i*1000 if i else 0:,.0f}・クリック率 {k/i if i else 0:.2%}・3秒 {s/i if i else 0:.1%}・押す {k/s if s else 0:.1%}｜注文 {o:.0f}・売上 {g:,.0f}・倍率 {gp/c if c else 0:.2f}・利益 {gp-c:+,.0f}")
    return c, k, o
W = .75
for a, b in (('2026-12-02', '2026-12-08'), ('2026-12-09', '2026-12-15'), ('2026-12-16', '2026-12-22'), ('2026-12-02', '2026-12-22')):
    x = ad('伸縮ガラスクリーナー 主A', '52565416390412', a, b, W); y = ad('伸縮ガラスクリーナー 主C', '52590122221812', a, b, W); ad('伸縮ガラスクリーナー sabuA', '52574893796212', a, b, W)
    P(f"   C の取り分 {y[0]/(x[0]+y[0]):.1%}・A の買われ方なら C の注文 {y[1]*x[2]/x[1]:.1f}件 → 実際 {y[2]:.0f}（この数以上 {ge(y[2], y[1]*x[2]/x[1]):.0%}）")
P('')
I = .81
ad('インソール v4-2 C', '52593663466412', '2026-12-18', '2026-12-22', I); ad('インソール v4-2 D', '52594297545412', '2026-12-22', '2026-12-22', I); ad('インソール v4-2 B', '52592594340212', '2026-12-13', '2026-12-22', I)
S = .65
ad('スピン A', '52593798792412', '2026-12-19', '2026-12-22', S); ad('スピン B', '52594297981212', '2026-12-22', '2026-12-22', S)
open('/home/user/LOOana/scripts/daily/ic1223/spin/ads_1223.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
