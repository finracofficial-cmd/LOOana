# -*- coding: utf-8 -*-
"""12/12 19:40 に取った Clarity（直近1・2・3日 × ブラウザ × 広告キャンペーン）を、引き算で24時間ずつの3つの窓に分ける。
  窓A＝12/09 19:40〜12/10 19:40（カード 0件の夜を含む）・窓B＝12/10 19:40〜12/11 19:40（カートが半分になった夜と 12/11 の悪い昼を含む）・
  窓C＝12/11 19:40〜12/12 19:40（良い日）。Clarity の「直近N日」は呼んだ時刻からの24時間ずつ、として置いた（未確認）。
入力: clarity_browser_campaign_d{1,2,3}_raw.json・../h18/shop_hourly_1120_1212_h18_raw.json（Shopify の来訪の時間別）"""
import json, collections, datetime
M = ['DeadClickCount', 'RageClickCount', 'QuickbackClick', 'ErrorClickCount', 'ScriptErrorCount', 'ExcessiveScroll']
NAME = {'DeadClickCount': '反応しないクリック', 'RageClickCount': 'イライラクリック', 'QuickbackClick': 'すぐ戻る', 'ErrorClickCount': 'エラーが出たクリック',
        'ScriptErrorCount': 'スクリプトのエラー', 'ExcessiveScroll': '行ったり来たりのスクロール'}
def load(n):
    d = {m['metricName']: m['information'] for m in json.load(open(f'clarity_browser_campaign_d{n}_raw.json'))}
    agg = collections.defaultdict(lambda: collections.Counter())
    for i in d['Traffic']:
        k = (i.get('Browser'), i.get('Campaign')); a = agg[k]
        a['sess'] += int(i['totalSessionCount']); a['bot'] += int(i['totalBotSessionCount'])
    for m in M:
        for i in d[m]:
            k = (i.get('Browser'), i.get('Campaign')); a = agg[k]
            s = float(i['sessionsCount']); a[m + '_n'] += s; a[m + '_w'] += s * float(i['sessionsWithMetricPercentage']) / 100; a[m + '_sub'] += float(i['subTotal'])
    for i in d['ScrollDepth']:
        k = (i.get('Browser'), i.get('Campaign')); agg[k]['scroll_x'] += float(i['averageScrollDepth']) * agg[k]['sess']
    for i in d['EngagementTime']:
        k = (i.get('Browser'), i.get('Campaign')); agg[k]['act_x'] += float(i['activeTime']) * agg[k]['sess']; agg[k]['tot_x'] += float(i['totalTime']) * agg[k]['sess']
    return agg
D = {n: load(n) for n in (1, 2, 3)}
W = {'A（12/09夜〜12/10夕）': (3, 2), 'B（12/10夜〜12/11夕）': (2, 1), 'C（12/11夜〜12/12夕）': (1, None)}
def window(a, b, f=lambda k: True):
    out = collections.Counter()
    for k, c in D[a].items():
        if f(k): out.update(c)
    if b:
        for k, c in D[b].items():
            if f(k): out.subtract(c)
    return out
out = []; pr = out.append
def line(lbl, c):
    s = c['sess']
    if s <= 0: return
    parts = [f"{lbl:<22} 来訪 {s:>5}（ボット {c['bot']}）"]
    for m in M:
        n = c[m + '_n']
        parts.append(f"{NAME[m]} {c[m+'_w']/n:.1%}" if n > 0 else f'{NAME[m]} —')
    parts.append(f"スクロール {c['scroll_x']/s:.1f}%・操作 {c['act_x']/s:.0f}秒")
    pr('  ' + '｜'.join(parts))
pr('■ 店全体（Clarity が記録した来訪。％＝その出来事があった来訪の割合）')
for w, (a, b) in W.items(): line(w, window(a, b))
pr('')
for br in ('InstagramApp', 'FacebookApp', 'MobileSafari', 'ChromeMobile'):
    pr(f'■ ブラウザ {br}')
    for w, (a, b) in W.items(): line(w, window(a, b, lambda k: k[0] == br))
    pr('')
# Shopify の来訪（同じ窓・時刻は20時で区切った近い値）と比べる
sh = json.load(open('../h18/shop_hourly_1120_1212_h18_raw.json'))['data']['s']['tableData']['rows']
H = {}
for r in sh:
    t = datetime.datetime.fromisoformat(r['hour'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)
    H[t.replace(tzinfo=None)] = (int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout']))
def shop(a, b):
    s = c = p = 0
    t = a
    while t < b:
        v = H.get(t, (0, 0, 0)); s += v[0]; c += v[1]; p += v[2]; t += datetime.timedelta(hours=1)
    return s, c, p
dt = datetime.datetime
SW = {'A': (dt(2026, 12, 9, 20), dt(2026, 12, 10, 20)), 'B': (dt(2026, 12, 10, 20), dt(2026, 12, 11, 20)), 'C': (dt(2026, 12, 11, 20), dt(2026, 12, 12, 19))}
pr('■ Shopify の来訪と比べる（Shopify は20時区切り・窓C は 18時台まで）')
for (w, (a, b)), (k, (x, y)) in zip(W.items(), SW.items()):
    c = window(a, b); s, ca, p = shop(x, y)
    pr(f"  {w}: Clarity {c['sess']}（ボットを除く {c['sess']-c['bot']}）↔ Shopify {s}（カート {ca}・{ca/s:.1%}・購入 {p}・{p/s:.2%}）＝Clarity÷Shopify {c['sess']/s:.2f}")
pr('')
# キャンペーン別（主な広告）の反応しないクリック・エラーが出たクリック
camp = collections.Counter()
for k, c in D[3].items(): camp[k[1]] += c['sess']
pr('■ 広告キャンペーン別（3つの窓・来訪 と 反応しないクリック／エラーが出たクリック／すぐ戻る の割合）')
for cp, _ in camp.most_common(12):
    s = [f'{cp}']
    for w, (a, b) in W.items():
        c = window(a, b, lambda k: k[1] == cp)
        if c['sess'] <= 0: s.append(f'{w[0]} —'); continue
        f = lambda m: (c[m + '_w'] / c[m + '_n']) if c[m + '_n'] > 0 else 0
        s.append(f"{w[0]} {c['sess']}人 反応なし {f('DeadClickCount'):.1%}・エラー {f('ErrorClickCount'):.1%}・すぐ戻る {f('QuickbackClick'):.1%}")
    pr('  ' + '｜'.join(s))
open('clarity_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
