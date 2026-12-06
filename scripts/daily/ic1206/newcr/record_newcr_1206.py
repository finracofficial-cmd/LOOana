# -*- coding: utf-8 -*-
"""12/06 15〜16時台に足した新しい動画2本（ナノガラス脱毛パッド２冬テスト／360°マルチクリップ車載スマホホルダー 広告C）の直読と記録。
保存した生の結果だけを読む（数字は手で写さない）。"""
import json, csv, os
D = os.path.dirname(os.path.abspath(__file__))
def J(f): return json.load(open(os.path.join(D, f), encoding='utf-8'))
def ads_of(raw):
    out = {}
    for c in raw['data']['data']['results']:
        for g in c['ad_groups']:
            for a in g['ads']:
                out[a['id']] = (g, a)
    return out
nano = {}; nano.update(ads_of(J('direct_nano_p1_1600_raw.json'))); nano.update(ads_of(J('direct_nano_p2_1600_raw.json')))
c360 = ads_of(J('direct_360_1600_raw.json'))
OTHER = ['ガラスクリーナー', 'ワイパー', '防眩', 'ノーズ', '4-in-1', 'インソール', 'レインガード', '爪やすり', 'W固定', '茶こし', 'マルチクリップ', '脱毛']  # 「サンバイザー」は 360° の取り付け場所として本文に出るので、商品名は「防眩」で見る
def feats(a): return {k: v.get('enroll_status') for k, v in a['creative']['degrees_of_freedom_spec']['creative_features_spec'].items()}
def show(label, new_id, old_id, ads, own):
    g, a = ads[new_id]; go, ao = ads[old_id]
    cr, co = a['creative'], ao['creative']
    txt = ' '.join(cr['headlines'] + cr['descriptions'])
    bad = [w for w in OTHER if w not in own and w in txt]
    fn, fo = feats(a), feats(ao)
    diff = sorted(k for k in set(fn) | set(fo) if fn.get(k) != fo.get(k))
    print(f'■ {label}')
    print(f'  広告セット {g["name"]}（{g["ad_group_id"]}）日予算 {g["daily_budget"]:,}・状態 {g["status"]}／広告 {a["name"]} {a["id"]}・審査 {a["review"]["status"]}・配信 {a["delivery_status"]}')
    print(f'  creative {a["creative_id"]}・動画 {cr["video_title"]}（asset {cr["asset_id"]}）・ボタン {cr["call_to_action"]}・リンク先 {cr["final_urls"][0]}')
    print(f'  見出し {len(cr["headlines"])}本・本文 {len(cr["descriptions"])}本・ほかの商品の言葉: {bad or "なし"}')
    print(f'  比べた広告 {go["name"]}／{ao["name"]}（{old_id}）: 動画 {co["video_title"]}・見出し同じ {cr["headlines"] == co["headlines"]}・本文同じ {cr["descriptions"] == co["descriptions"]}・ボタン同じ {cr["call_to_action"] == co["call_to_action"]}')
    print('  設定の違い（新/元）: ' + ('なし' if not diff else '・'.join(f'{k} {fn.get(k)}/{fo.get(k)}' for k in diff)))
    print(f'  商品の拡張 {fn.get("product_extensions")}・商品閲覧 {fn.get("product_browsing")}・Advantage+ クリエイティブ {fn.get("advantage_plus_creative")}')
    assert not bad
    return g, a
gN, aN = show('ナノガラス脱毛パッド（別の広告セット・同じキャンペーン 6982162094208）', '52591064841012', '6982375685008', nano, ['脱毛'])
g3, a3 = show('360°マルチクリップ車載スマホホルダー（今の広告セットに広告を1本・型 E）', '52591066737012', '52585953590612', c360, ['マルチクリップ'])
assert gN['daily_budget'] == 8000 and g3['daily_budget'] == 8000
print('  ナノガラス脱毛パッド２（今の A）の日予算:', [g['daily_budget'] for g, a in nano.values() if a['id'] == '6982375685008'][0])

# 変更履歴（12/06 UTC の日・日本時間 9時〜）
h = J('meta_history_1206_1559_raw.json')['data']['data']['results']['platform_change_list']
print('\n■ 変更履歴（新しい2本に関わる行・日本時間）')
from datetime import datetime, timedelta
for r in reversed(h):
    if r['campaign_id'] in ('52591064840812', '52591064841012', '52591066737012'):
        t = (datetime.strptime(r['timestamp'][:19], '%Y-%m-%dT%H:%M:%S') + timedelta(hours=9)).strftime('%H:%M:%S')
        v = r['change_values'].get('new_value')
        v = v.get('new_value') if isinstance(v, dict) else v
        print(f'  {t} {r["operation"]} {r["campaign_name"]} {v if isinstance(v,(str,int)) else ""}')

# 今日の数字（途中）
m = J('meta_today_newcr_1600_raw.json')['data']['data']
print('\n■ Meta 今日（途中・', m.split('\n')[0][:4], '行）'); print(m)
s = J('sales_today_nanoutm_1600_raw.json')['data']
rows = s['nanoutm']['tableData']['rows']
print('■ ナノガラス脱毛パッドの注文の入口（12/01〜12/06 途中・utm_content＝広告のID）')
for r in rows: print('  ', r['order_utm_campaign'], r['order_utm_content'], r['orders'], r['gross_sales'])
assert any(r['order_utm_content'] == '6982375685008' for r in rows)
o = J('orders_1450_1600_raw.json')['data']['orders']['edges']
tea = [e['node'] for e in o if any('茶こし' in li['node']['title'] for li in e['node']['lineItems']['edges'])]
print('■ スライド式スティック茶こしの注文')
for n in tea:
    u = n['customerJourneySummary']['lastVisit']['utmParameters']
    t = (datetime.strptime(n['createdAt'][:19], '%Y-%m-%dT%H:%M:%S') + timedelta(hours=9)).strftime('%H:%M')
    print(f'  {n["name"]} {t} 入口 {n["customerJourneySummary"]["lastVisit"]["source"]} utm_campaign {u["campaign"]} utm_content {u["content"]}')
assert tea and tea[0]['customerJourneySummary']['lastVisit']['utmParameters']['content'] == '52591062769012'

# 日予算の合計（スナップショットの最新値 ＋ 新しい広告セット）
last = {}
for r in csv.DictReader(open('data/budget-snapshots.csv', encoding='utf-8')):
    if r['snapshot_date'].startswith('2026-12-06'): last[r['adset']] = int(r['daily_budget'])
tot = sum(last.values())
print(f'\n日予算の合計: 新しい広告セットを足す前 {tot:,} → 足したあと {tot + 8000:,}')
assert tot == 179000
# 判断の線（ナノガラス脱毛パッド２冬テスト）
P, C = 3980, 757
print(f'事故停止（購入0のまま）: ({P}−{C})×3 = {(P-C)*3:,}円')
