# -*- coding: utf-8 -*-
"""12/02 Safari で見た人の買う率が低い理由（Clarity の Data Export API・直近72時間＝12/02 14:30 まで）＋ Shopify（11/2〜12/1）＋ Meta（配置×端末）
入力: browser_channel_source_3d_raw.json・browser_device_3d_raw.json（Clarity）／shopify_safari_referrer_*・shopify_threads_browser_*（Shopify）／meta_platform_device_*（Meta）"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
L = []; P = L.append
c = {m['metricName']: m['information'] for m in json.load(open(D + 'browser_channel_source_3d_raw.json', encoding='utf-8'))}
key = lambda r: (r['Browser'], r.get('Channel'), r.get('Source'))
eng = {key(r): r for r in c['EngagementTime']}; sc = {key(r): r for r in c['ScrollDepth']}
qb = {key(r): r for r in c['QuickbackClick']}; dc = {key(r): r for r in c['DeadClickCount']}
P('■ Clarity（直近72時間）: 広告のクリックで来た人（Source=facebook）をブラウザ別に')
for b, name in (('MobileSafari', 'Safari（iPhone）'), ('ChromeMobile', 'Chrome（主に Android）'), ('InstagramApp', 'Instagram のアプリの中'), ('FacebookApp', 'Facebook のアプリの中')):
    k = (b, 'Other', 'facebook'); t = [r for r in c['Traffic'] if key(r) == k][0]
    P(f"  {name}: セッション {t['totalSessionCount']}・操作していた時間 {eng[k]['activeTime']}秒（開いていた時間 {eng[k]['totalTime']}秒）・スクロール {sc[k]['averageScrollDepth']}%・すぐ戻った {qb[k]['sessionsWithMetricPercentage']}%・反応しないクリック {dc[k]['sessionsWithMetricPercentage']}%")
s = json.load(open(D + 'shopify_safari_referrer_1102_1201_raw.json', encoding='utf-8'))['rows']; st = sum(int(r[3]) for r in s)
P(f'■ Shopify（11/2〜12/1・人だけ）: Mobile Safari の来訪 {st:,} の入口')
for r in s[:5]: P(f'  {r[0] or "（空）"}/{r[1] or "（空）"}/utm_medium={r[2] or "（なし）"}: 来訪 {int(r[3]):,}・カート {r[4]}・決済画面 {r[5]}・買った {r[6]}（{int(r[6])/int(r[3])*100:.2f}%）')
th = json.load(open(D + 'shopify_threads_browser_1102_1201_raw.json', encoding='utf-8'))['rows']
P('  入口が threads と分かる来訪のブラウザ: ' + '・'.join(f'{r[0]} {r[1]}' for r in th) + '（iPhone の Threads から来た人は入口が空になり、Safari 側に入っている可能性。未確認）')
m = json.load(open(D + 'meta_platform_device_1102_1201_raw.json', encoding='utf-8'))['data']['data'].split('\n')[1:]
P('■ Meta（11/2〜12/1）: 配置×端末の リンククリック・購入（Meta 計上）')
for r in m:
    x = r.strip().split(',')
    if x[1] in ('iphone', 'android_smartphone') and x[0] in ('instagram', 'facebook', 'threads'):
        clk = int(x[3]); pur = int(x[4]) if x[4] not in ('', 'null') else 0
        P(f'  {x[0]}・{x[1]}: 広告費 {float(x[2]):,.0f}・クリック {clk:,}・購入 {pur}（クリックあたり {pur/clk*100:.2f}%・1購入の広告費 {float(x[2])/max(pur,1):,.0f}円）')
open(D + 'safari_1202.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
