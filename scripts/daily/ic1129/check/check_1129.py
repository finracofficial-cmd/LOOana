# -*- coding: utf-8 -*-
"""11/29 13:4x「広告でエラーはない？大丈夫？」の確認。
① アカウントと広告の状態（data_query: account_status・campaignstatus・adsetstatus・adstatus・adreview_feedback。11/10〜29 に広告費が出た広告）
② 配信中のキャンペーンの一覧と、今日の時間ごとの広告費（08:29〜08:30 の変更のあとも出ているか）
③ 08:32 より後の変更履歴（審査・課金・操作）
④ 13:35 に編集された 快適マジックインソール v3 の広告A の今の中身（直読）
入力: ad_status_1110_1129_1350_raw.json・campaigns_enabled_1129_1347_raw.json・meta_hourly_camp_1129_1347_raw.json・meta_history_1128_1129utc_1346_raw.json・direct_insole_v3_1352_raw.json・data/budget-snapshots.csv"""
import json, os, csv, collections, datetime
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
out = []
def P(s=''): print(s); out.append(s)
def rows(f):
    r = []
    for l in json.load(open(D0 + f))['data']['data'].split('\n')[1:]:
        l = l.strip()
        if l: r.append(next(csv.reader([l])))
    return r
# ① 状態
S = rows('ad_status_1110_1129_1350_raw.json'); assert len(S) == 55
P(f"■ ① 状態（13:50 の取得・11/10〜29 に広告費が出た広告 {len(S)}本）: アカウント {set(r[0] for r in S)}")
act = [r for r in S if r[2] == 'ACTIVE']; bad = [r for r in S if r[8] in ('DISAPPROVED', 'WITH_ISSUES', 'PENDING_REVIEW', 'IN_PROCESS', 'PENDING_BILLING_INFO') or r[10]]
P(f"  配信中のキャンペーンの広告 {len(act)}本: 広告の状態 {dict(collections.Counter(r[8] for r in act))}・広告セットの状態 {dict(collections.Counter(r[5] for r in act))}・審査の指摘（adreview_feedback）がある広告 {sum(1 for r in act if r[10])}本")
P(f"  止めてあるキャンペーンの広告 {len(S)-len(act)}本: 広告の状態 {dict(collections.Counter(r[8] for r in S if r[2] != 'ACTIVE'))}")
P(f"  却下・問題あり・審査待ち・指摘つきの広告: {len(bad)}本" + (''.join(f"\n    {r[1]}／{r[6]}: {r[8]}・{r[10]}" for r in bad)))
# ② 配信
EN = [c['name'] for c in json.load(open(D0 + 'campaigns_enabled_1129_1347_raw.json'))['data']['data']['results']]; DS = collections.Counter(c['platform_details']['delivery_status'] for c in json.load(open(D0 + 'campaigns_enabled_1129_1347_raw.json'))['data']['data']['results'])
assert set(EN) == {r[1] for r in act}
H = collections.defaultdict(dict)
for r in rows('meta_hourly_camp_1129_1347_raw.json'): H[r[1]][int(r[0][:2])] = int(r[2])
SN = collections.defaultdict(int)
for r in csv.reader(open('data/budget-snapshots.csv', newline='')):
    if r and r[0] == '2026-11-29': SN[r[1]] = SN[r[1]] + int(r[3])
ch = {}
for r in csv.reader(open('data/budget-snapshots.csv', newline='')):
    if r and r[0] == '2026-11-29a': ch[(r[1], r[2])] = int(r[3])
B = {}
for r in csv.reader(open('data/budget-snapshots.csv', newline='')):
    if r and r[0] in ('2026-11-29', '2026-11-29a'): B[(r[1], r[2])] = int(r[3])
BC = collections.defaultdict(int)
for (c, a), v in B.items(): BC[c] += v
REN = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '快適マジックインソール v3': '快適マジックインソール'}
P(f"■ ② 配信中のキャンペーン {len(EN)}本（13:47 の直読・配信の状態 {dict(DS)}）と、今日（11/29）の広告費（0〜13時台。13時台は取り込み途中）")
tot = 0
for c in sorted(EN, key=lambda c: -sum(H[c].values())):
    h = H[c]; s = sum(h.values()); tot += s; after = [h.get(x, 0) for x in range(9, 14)]
    P(f"  {c}: 今日 {s:,}円（日予算 {BC[REN.get(c, c)]:,}）・9〜13時台 " + '／'.join(f'{x:,}' for x in after) + ('' if all(after[:4]) else '  ← 0 の時間あり'))
g = H['クリア仕上げガラスクロス']; P(f"  （止めた）クリア仕上げガラスクロス: 0〜8時台 {sum(v for k, v in g.items() if k <= 8):,}円・9時台より後 {sum(v for k, v in g.items() if k >= 9):,}円")
P(f"  配信中12本の今日の合計 {tot:,}円・日予算の合計 {sum(BC[REN.get(c, c)] for c in EN):,}円")
# ③ 変更履歴
HI = json.load(open(D0 + 'meta_history_1128_1129utc_1346_raw.json'))['data']['data']['results']['platform_change_list']
jst = lambda t: (datetime.datetime.strptime(t[:19], '%Y-%m-%dT%H:%M:%S') + datetime.timedelta(hours=9))
AD = {r[7]: f"{r[1]}／広告{r[6]}（キャンペーンは {'配信中' if r[2] == 'ACTIVE' else '停止中'}）" for r in S}
P('■ ③ 11/29 08:32 より後の変更履歴（13:46 の取得）')
for h in sorted([h for h in HI if jst(h['timestamp']) > datetime.datetime(2026, 11, 29, 8, 32)], key=lambda x: x['timestamp']):
    cv = h['change_values']; who = 'Meta' if h['actor_name'] == 'Meta' else 'ユーザー'
    if h['operation'] == 'AD_ACCOUNT_BILLING_CHARGE': P(f"  {jst(h['timestamp']):%H:%M} 課金 {cv['new_value']:,}円（Meta）")
    else: P(f"  {jst(h['timestamp']):%H:%M} {AD.get(h['campaign_id'], h['campaign_name'])}: {cv.get('old_value')} → {cv.get('new_value')}（{who}）")
# ④ インソール v3 の広告A
ad = json.load(open(D0 + 'direct_insole_v3_1352_raw.json'))['data']['data']['results'][0]['ad_groups'][0]; a = ad['ads'][0]; cr = a['creative']; f = cr['degrees_of_freedom_spec']['creative_features_spec']
other = [t for t in cr['headlines'] + cr['descriptions'] if not any(w in t for w in ('インソール', '足', 'セール', 'カット', '高反発', '衝撃'))]
P(f"■ ④ 快適マジックインソール v3 の広告A（13:52 の直読）: 審査 {a['review']['status']}・配信 {a['delivery_status']}・日予算 {ad['daily_budget']:,}・ボタン {cr['call_to_action']}・動画 {cr['video_title']}（素材 {cr['asset_id']}）・見出し {len(cr['headlines'])}本／本文 {len(cr['descriptions'])}本（インソールの文でないもの {len(other)}本）・商品閲覧 {f['product_browsing']['enroll_status']}・商品の拡張 {f['product_extensions']['enroll_status']}・リンク先 {cr['final_urls'][0].split('/')[-1][:40]}")
P('  本文に「忘れろ」を含むもの: ' + str(sum(1 for t in cr['descriptions'] if '忘れろ' in t)) + '本')
open(D0 + 'check_1129.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
