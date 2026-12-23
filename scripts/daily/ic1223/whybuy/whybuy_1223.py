# -*- coding: utf-8 -*-
"""12/23 ユーザー「なぜ来た人が買わないのか？分析してよ」 0〜10時台どうし（12/23 は 10:50 ごろの取得で10時台は途中）
来た人 → すぐ帰らなかった人（1−bounce_rate）→ カート → 決済画面 → 買った に分ける"""
import json, math, datetime, collections, statistics as st
F = json.load(open('shop_funnel_h10_raw.json', encoding='utf-8'))['data']
G = json.load(open('shop_region_nr_h10_raw.json', encoding='utf-8'))['data']
R = lambda d, k: d[k]['tableData']['rows']
TD = '2026-12-23'; HOL = {'2026-10-12', '2026-11-03', '2026-11-23'}; DROP = {'2026-12-14'}
out = []; P = out.append
le = lambda k, m: sum(math.exp(-m + i*math.log(m) - math.lgamma(i+1)) for i in range(k+1)) if m > 0 else 1
wk = lambda d: datetime.date.fromisoformat(d).weekday() >= 5 or d in HOL
T = {}
for r in R(F, 't'):
    n = int(r['sessions']); e = round(n*(1-float(r['bounce_rate'])))
    T[r['day']] = dict(n=n, e=e, c=int(r['sessions_with_cart_additions']), k=int(r['sessions_that_reached_checkout']),
                       o=int(r['sessions_that_completed_checkout']), dur=float(r['average_session_duration']), pv=int(r['pageviews']))
t = T[TD]
def line(lbl, days):
    s = {x: sum(T[d][x] for d in days) for x in ('n', 'e', 'c', 'k', 'o', 'pv')}
    m = len(days)
    P(f"{lbl}（{m}日）｜来た {s['n']/m:.0f}人｜すぐ帰らず見た {s['e']/m:.0f}人（{s['e']/s['n']:.1%}）｜カート {s['c']/m:.1f}人（来た人の {s['c']/s['n']:.2%}・見た人の {s['c']/s['e']:.1%}）｜決済画面 {s['k']/m:.1f}｜買った {s['o']/m:.1f}人（カートの {s['o']/s['c']:.0%}・来た人の {s['o']/s['n']:.2%}）｜1来訪のページ {s['pv']/s['n']:.2f}")
    return s
P('① 来た人がどこで減ったか')
days = [d for d in T if d != TD and d not in DROP]
wd = [d for d in days if not wk(d)]
A = line('10/01〜11/14 の平日', [d for d in wd if d < '2026-11-15'])
line('11/16〜12/11 の平日', [d for d in wd if '2026-11-16' <= d <= '2026-12-11'])
B = line('12/15〜22 の平日', [d for d in wd if d >= '2026-12-15'])
line('12/19〜20 の土日', ['2026-12-19', '2026-12-20'])
for d in ('2026-12-21', '2026-12-22', TD): line(d[5:], [d])
P('')
P('② 今日の位置（10/01〜12/22 の同じ時刻・12/14 を除く82日。今日より低い日）')
for lbl, f in (('来た人', lambda x: x['n']), ('すぐ帰らず見た割合', lambda x: x['e']/x['n']), ('来た人のカート率', lambda x: x['c']/x['n']),
               ('見た人のカート率', lambda x: x['c']/x['e']), ('カートのあと買った割合', lambda x: x['o']/x['c']), ('1来訪で見たページ', lambda x: x['pv']/x['n'])):
    v = sorted(f(T[d]) for d in days); x = f(t)
    P(f"  {lbl}: 今日 {x:.3f}｜真ん中 {st.median(v):.3f}｜{v[0]:.3f}〜{v[-1]:.3f}｜今日より低い日 {sum(y < x for y in v)}/{len(v)}")
exp = t['e']*B['c']/B['e']; P(f"  見た人 {t['e']}人 × 12/15〜22 の平日の {B['c']/B['e']:.1%} ＝ {exp:.1f}人 → カート {t['c']}人（この数以下 {le(t['c'], exp):.0%}）")
exp2 = t['n']*B['c']/B['n']; P(f"  来た人 {t['n']}人 × {B['c']/B['n']:.2%} ＝ {exp2:.1f}人 → {t['c']}人（この数以下 {le(t['c'], exp2):.0%}）")
def seg(rows, key, title, basis):
    P(''); P(title)
    a = collections.defaultdict(lambda: [0]*8)
    for r in rows:
        k = key(r); d = r['day']; i = 0 if d == TD else (4 if d in basis else None)
        if i is None: continue
        n = int(r['sessions']); a[k][i] += n; a[k][i+1] += round(n*(1-float(r['bounce_rate']))) if 'bounce_rate' in r else 0
        a[k][i+2] += int(r['sessions_with_cart_additions']); a[k][i+3] += int(r['sessions_that_completed_checkout'])
    tn = tc = te = 0
    for k, v in sorted(a.items(), key=lambda z: -z[1][0]):
        if v[0] < 8 and v[4] < 60: continue
        ec = v[0]*v[6]/v[4] if v[4] else None; eo = v[0]*v[7]/v[4] if v[4] else None
        tn += v[0]; tc += v[2]; te += ec or 0
        P(f"  {k}: 来た {v[0]}・見た {v[1]}（{v[1]/v[0]:.0%}）｜カート {v[2]}（見込み {ec:.1f}）｜買った {v[3]}（{eo:.1f}）｜ふだん 見た {v[5]/v[4]:.0%}・カート {v[6]/v[4]:.1%}" if v[0] and v[4] else f"  {k}: {v}")
    P(f"  合計 来た {tn}・カート {tc} ↔ 見込み {te:.1f}（この数以下 {le(tc, te):.0%}）")
bas = {d for d in wd if d >= '2026-12-15'}
NM = {'washable-reusable-fuzz': 'ナノガラス脱毛パッド', 'nano-fine-fiber': '伸縮ガラスクリーナー', 'vacuum-adsorption': 'W固定スマホ車載ホルダー', 'high-end-nose': 'スマートノーズEMS美顔器',
      'portable-small': '4-in-1マルチクリーナー', 'soft-super': '快適マジックインソール', 'waterproof-film': 'クリアビューレインガードフィルム', 'vehicle-mounted': '高見えレザードアポケット',
      'soft-silicone': 'ワイド水切りワイパー', 'anti-freeze-glass': '油膜除去＆撥水ガラスクリーナー', 'solar-powered': 'ソーラー充電式トランクセンサーライト', 'cross-border-kim': 'ホットビューラー',
      'long-handle-tele': '電動スピンスクラバー', 'car-day-and-night': '2WAY防眩サンバイザー', 'car-phone-holder': '360°マルチクリップ車載スマホホルダー'}
def nm(r):
    p = r['landing_page_path'] or ''
    for k, v in NM.items():
        if k in p: return v
    return 'ほかの商品ページ' if '/products/' in p else 'トップ・記事など'
seg(R(F, 'lp'), nm, '③ 着いたページごと（ふだん＝12/15〜22 の平日・0〜10時台）', bas)
seg(R(F, 'os'), lambda r: f"{r['session_device_os']}・{(r['referrer_name'] or 'なし')}", '④ 端末 × 入口', bas)
JP = {'Tokyo','Kanagawa','Chiba','Saitama','Ibaraki','Tochigi','Gunma','Yamanashi'}
W = {'Osaka','Hyōgo','Kyoto','Nara','Shiga','Wakayama'}
def rg(r):
    x = r['session_region'] or '不明'
    return '関東・山梨' if x in JP else '近畿' if x in W else '不明' if x == '不明' else 'ほか'
seg(R(G, 'rg'), rg, '⑤ 地域', bas)
P(''); P('⑥ 初めて買う人と2回目以降の人（0〜10時台の注文）')
N = collections.defaultdict(dict)
for r in R(G, 'nr'): N[r['day']][r['new_or_returning_customer']] = int(r['orders'])
for lbl, ds in (('12/01〜22', [d for d in N if d != TD and d not in DROP]), ('12/23', [TD])):
    a = sum(N[d].get('New', 0) for d in ds)/len(ds); b = sum(N[d].get('Returning', 0) for d in ds)/len(ds)
    P(f"  {lbl}: 初めて {a:.1f}・2回目以降 {b:.1f}")
open('whybuy_1223.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
