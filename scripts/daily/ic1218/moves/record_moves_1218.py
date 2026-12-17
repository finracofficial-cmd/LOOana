# -*- coding: utf-8 -*-
"""12/18 04:20〜04:22 の予算の変更と停止（ユーザー「広告調整したわ」・iPhone の広告マネージャ）の記録。
確かめ方: 変更履歴（meta_history_1217_1218utc_0427_raw.json・04:27 取得・操作した人の名前は「ユーザー」に置き換えて保存）
＋ 配信中の一覧（campaigns_enabled_0427_raw.json）＋ 直読（direct_clip360_0430_raw.json）
2WAY防眩サンバイザーの通算は data/daily（11/27〜12/17・確定と暫定）＋ Meta の通算（meta_visor_1127_1218_0430_raw.json・04:30 取得）"""
import json, csv, os, datetime, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'; R = D + '../../../../'
JST = datetime.timezone(datetime.timedelta(hours=9))
H = json.load(open(D + 'meta_history_1217_1218utc_0427_raw.json', encoding='utf-8'))['data']['data']['results']['platform_change_list']
ch = []
for x in H:
    t = datetime.datetime.strptime(x['timestamp'], '%Y-%m-%dT%H:%M:%S%z').astimezone(JST)
    if t < datetime.datetime(2026, 12, 18, 0, 10, tzinfo=JST): continue
    assert x['actor_name'] == 'ユーザー' and x['application_name'] == 'Ads Manager App for iOS', x
    if x['operation'] == 'UPDATE_AD_SET_BUDGET':
        ch.append((t.strftime('%H:%M'), x['campaign_name'], x['change_values']['old_value']['old_value'], x['change_values']['new_value']['new_value']))
    elif x['operation'] == 'UPDATE_CAMPAIGN_RUN_STATUS':
        ch.append((t.strftime('%H:%M'), x['campaign_name'], x['change_values']['old_value'], x['change_values']['new_value']))
    else:
        assert x['operation'] == 'UPDATE_AD_SET_RUN_STATUS', x['operation']   # 予算の保存にともなう「処理待ち → アクティブ」だけ
ch.sort()
assert ch == [('04:20', '伸縮ガラスクリーナー', 13000, 11000), ('04:20', '伸縮ガラスクリーナー sabu', 13000, 11000), ('04:21', '4-in-1マルチクリーナー', 12000, 9500),
              ('04:21', 'スマートノーズEMS美顔器v2', 20000, 16000), ('04:22', '2WAY防眩サンバイザー', 'アクティブ', 'オフ'),
              ('04:22', 'クリアビューレインガードフィルムv2', 6500, 5500), ('04:22', '高見えレザードアポケットv2', 12000, 8000)], ch
en = [c['name'] for c in json.load(open(D + 'campaigns_enabled_0427_raw.json'))['data']['data']['results']]
assert len(en) == 13 and '2WAY防眩サンバイザー' not in en, en
c3 = json.load(open(D + 'direct_clip360_0430_raw.json'))['data']['data']['results'][0]
assert c3['ad_groups'][0]['daily_budget'] == 4000 and c3['status'] == 'ENABLED'

# 予算の記録（部分・2026-12-18a）
F = R + 'data/budget-snapshots.csv'; LAB = '2026-12-18a'
rows = list(csv.DictReader(open(F)))
state = collections.OrderedDict(((r['campaign'], r['adset']), int(r['daily_budget'])) for r in rows if r['snapshot_date'] == '2026-12-18')
assert sum(state.values()) == 171000
NEW = [(('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'), 13000, 11000), (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), 13000, 11000),
       (('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2'), 20000, 16000), (('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'), 12000, 9500),
       (('高見えレザードアポケットv2', '高見えレザードアポケットv2'), 12000, 8000), (('クリアビューレインガードフィルムv2', 'クリアビューレインガードフィルムv2'), 6500, 5500),
       (('2WAY防眩サンバイザー', '2WAY防眩サンバイザー'), 6500, 0)]
for k, old, new in NEW:
    assert state[k] == old, (k, state[k]); state[k] = new
total = sum(state.values()); assert total == 149000, total
if not any(r['snapshot_date'] == LAB for r in rows):
    with open(F, 'a', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); [w.writerow([LAB, k[0], k[1], new]) for k, old, new in NEW]

# 2WAY防眩サンバイザーの通算（出してから 11/27 14:57〜）
PRICE, COST = 3980, 956
g = dsc = 0; byday = {}
for r in csv.DictReader(open(R + 'data/daily/daily_sales.csv')):
    if r['name'] == '2WAY防眩サンバイザー': g += int(r['gross']); dsc += int(r['disc']); byday[r['date']] = (int(r['gross']), int(r['disc']))
ad = 0; adday = {}
for r in csv.DictReader(open(R + 'data/daily/daily_ad.csv')):
    if r['campaign'] == '2WAY防眩サンバイザー': ad += int(r['cost']); adday[r['date']] = int(r['cost'])
assert g % PRICE == 0; u = g // PRICE; sales = g - dsc; cogs = u * COST; gp = sales - cogs
def win(a, b):
    gg = sum(v[0] for k, v in byday.items() if a <= k <= b); dd = sum(v[1] for k, v in byday.items() if a <= k <= b); aa = sum(v for k, v in adday.items() if a <= k <= b)
    uu = gg // PRICE; return uu, aa, (gg - dd - uu * COST) / aa, gg - dd - uu * COST - aa
m = json.load(open(D + 'meta_visor_1127_1218_0430_raw.json'))['data']['data'].split('\n')[1].strip().split(',')
mc, mi, mk = int(m[2]), int(m[3]), int(m[4])
out = ['# 12/18 04:20〜04:22 の予算の変更と停止（ユーザー「広告調整したわ」・iPhone の広告マネージャ）',
       '# 確かめ方: 変更履歴（04:27 取得・操作した人の名前は「ユーザー」に置き換えて保存）＋ 配信中の一覧（04:27）＋ 直読（04:30・360°マルチクリップ車載スマホホルダー）',
       '04:20 伸縮ガラスクリーナー sabu 13,000 → 11,000・主 13,000 → 11,000（一覧どおり・4-2 の戻し）',
       '04:21 スマートノーズEMS美顔器 v2 20,000 → 16,000（一覧どおり）',
       '04:21 4-in-1マルチクリーナー 12,000 → 9,500（一覧は 9,600）',
       '04:22 高見えレザードアポケット v2 12,000 → 8,000（一覧どおり・4-2 の戻し）',
       '04:22 クリアビューレインガードフィルム v2 6,500 → 5,500（一覧は 5,200）',
       '04:22 2WAY防眩サンバイザーのキャンペーンを停止（一覧は「5,200 に下げるか停止」・こちらは停止を勧めていた）',
       '未実行: 360°マルチクリップ車載スマホホルダー 4,000 のまま（一覧は 3,200・直読で確認）',
       '動かしていない（一覧どおり）: ナノガラス脱毛パッド２ 21,000・冬テスト 8,000・W固定スマホ車載ホルダー 主 4,000／-sab 8,000・ワイド水切りワイパー 8,000・快適マジックインソール v4-2 8,000・カタログ全部（テスト）11,000・ポータブルヒートシーラーv3 8,000・携帯電動シェーバーv3 8,000',
       f'日予算の合計 171,000 → {total:,}・配信中 {len(en)}キャンペーン（budget-snapshots {LAB}）',
       '上げたものは無い＝12/19 朝の 4-2 の判定は無し。毎日版なので 12/19 朝も全部を判定する',
       '',
       '# 2WAY防眩サンバイザー（11/27 14:57〜12/18 04:22）の通算',
       f'Shopify・data/daily（11/27〜12/17）: {u}個・売上（値引後）{sales:,}・原価 {cogs:,}・広告費 {ad:,}・倍率 {gp/ad:.2f}・利益 {gp-ad:+,}',
       f'Meta の通算（〜12/18 04:30）: 広告費 {mc:,}・表示 {mi:,}・クリック {mk:,}・1人呼ぶ値段 {mc/mk:.0f}円・クリック率 {mk/mi:.2%}（12/18 の 0時〜停止までの広告費 {mc-ad:,}・12/18 の注文は未取得）']
for lab, a, b in (('最初の7日 11/27〜12/03', '2026-11-27', '2026-12-03'), ('12/04〜12/13', '2026-12-04', '2026-12-13'), ('最後の4日 12/14〜12/17', '2026-12-14', '2026-12-17')):
    uu, aa, rr, pp = win(a, b); out.append(f'  {lab}: {uu}個・広告費 {aa:,}・倍率 {rr:.2f}・利益 {pp:+,.0f}')
open(D + 'record_moves_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
