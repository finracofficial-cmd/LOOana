# -*- coding: utf-8 -*-
"""11/29 08:3x「うん広告費調整してみた」: Meta の変更履歴（UTC 11/28＝日本時間 11/28 09:00〜）から、11/29 のスナップショット（08:15 の確認）より後の操作を読み、
data/budget-snapshots.csv に 2026-11-29a として足す。止めたガラスクロスの出してからの数字もまとめる。
入力: meta_history_1128utc_0832_raw.json・meta_ad_new_1129_0833_raw.json・new_products_sales_1127_1129_0833_raw.json・../../o1128/meta_ad_1127_raw.json・../../o1128/meta_ad_1128_raw.json・data/budget-snapshots.csv"""
import json, os, csv, datetime
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
H = json.load(open(D0 + 'meta_history_1128utc_0832_raw.json'))['data']['data']['results']['platform_change_list']
jst = lambda t: (datetime.datetime.strptime(t[:19], '%Y-%m-%dT%H:%M:%S') + datetime.timedelta(hours=9))
REN = {'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '快適マジックインソール v3': '快適マジックインソール'}
SN = {}; rows = list(csv.reader(open('data/budget-snapshots.csv', newline='')))
for r in rows[1:]:
    if r and r[0] == '2026-11-29': SN[r[2]] = (r[1], int(r[3]))
assert len(SN) == 26 and sum(v for _, v in SN.values()) == 184500 and not any(r and r[0] == '2026-11-29a' for r in rows)
out = []; add = []
def P(s): print(s); out.append(s)
user = [h for h in H if h['actor_name'] != 'Meta' and jst(h['timestamp']) > datetime.datetime(2026, 11, 29, 8, 15)]
P(f"変更履歴（取得 11/29 08:32・いちばん新しい操作 {jst(H[0]['timestamp']):%m/%d %H:%M:%S}）: 11/29 08:15 より後のユーザーの操作 {len(user)}件")
for h in sorted(user, key=lambda x: x['timestamp']):
    cv = h['change_values']
    if h['operation'] == 'UPDATE_AD_SET_BUDGET':
        o = cv['old_value']['old_value']; n = cv['new_value']['new_value']; camp, was = SN[h['campaign_name']]; assert was == o, (h['campaign_name'], was, o)
        P(f"  {jst(h['timestamp']):%H:%M:%S} {camp}／{h['campaign_name']}: 日予算 {o:,} → {n:,}（{n-o:+,}・{n/o-1:+.1%}）"); add.append(['2026-11-29a', camp, h['campaign_name'], str(n)])
    elif h['operation'] == 'UPDATE_CAMPAIGN_RUN_STATUS':
        assert cv['old_value'] == 'アクティブ' and cv['new_value'] == 'オフ'; camp, was = SN[h['campaign_name']]
        P(f"  {jst(h['timestamp']):%H:%M:%S} {h['campaign_name']}: キャンペーンを停止（アクティブ → オフ）・日予算 {was:,} → 記録は 0"); add.append(['2026-11-29a', camp, h['campaign_name'], '0'])
    elif '処理待ち' in (cv.get('old_value'), cv.get('new_value')): pass   # 予算を変えたときに一緒に出る「処理待ち」の出入り
    else: raise SystemExit(('知らない操作', h['operation'], h['campaign_name']))
assert len(add) == 4, add
tot = sum(v for _, v in SN.values()); new = tot + sum(int(a[3]) - SN[a[2]][1] for a in add)
P(f"日予算の合計 {tot:,} → {new:,}・配信中 {sum(1 for c in {v[0] for v in SN.values() if v[1] > 0})} → {len({v[0] for k, v in SN.items() if (int(next((a[3] for a in add if a[2] == k), v[1])) > 0)})}本")
with open('data/budget-snapshots.csv', 'a', newline='') as f: csv.writer(f, lineterminator='\r\n').writerows(add)
# 止めたガラスクロスの出してからの数字
z = lambda x: 0 if x in ('null', '') else int(x)
def mrows(f): return [l.strip().split(',') for l in json.load(open(f))['data']['data'].split('\n')[1:] if l.strip()]
nm = 'クリア仕上げガラスクロス'; rs = [r for f in ('scripts/daily/o1128/meta_ad_1127_raw.json', 'scripts/daily/o1128/meta_ad_1128_raw.json', D0 + 'meta_ad_new_1129_0833_raw.json') for r in mrows(f) if r[1] == nm]; assert [r[0] for r in rs] == ['2026-11-27', '2026-11-28', '2026-11-29']
cost = sum(z(r[4]) for r in rs); imp = sum(z(r[5]) for r in rs); clk = sum(z(r[6]) for r in rs); atc = sum(z(r[8]) for r in rs)
S = [r for r in json.load(open(D0 + 'new_products_sales_1127_1129_0833_raw.json'))['rows'] if nm in r[0]]; o = sum(int(r[2]) for r in S); net = sum(int(float(r[3])) + int(float(r[4])) for r in S); q = sum(int(r[5]) for r in S)
gp = net - q * 757   # 売れた2個は グレー / 30x30cm（原価 757・o1128/var_1128_raw.json）
assert q == 2 and [r[1][:10] for r in S] == ['2026-11-28']
P(f"ガラスクロス（11/27 22:32〜11/29 08:29）: 広告費 {cost:,}（" + '・'.join(f"{r[0][5:]} {z(r[4]):,}" for r in rs) + f"。11/29 は 08:33 の取得で取り込み途中）・表示 {imp:,}・クリック {clk}（クリック率 {clk/imp:.2%}・クリック1回 {cost/clk:.0f}円）・カート（Meta）{atc}・注文 {o}件・{q}個・売上 {net:,}・粗利 {gp:,} → 倍率 {gp/cost:.2f}・利益 {gp-cost:+,}")
v = [r for r in mrows(D0 + 'meta_ad_new_1129_0833_raw.json') if r[1] == '2WAY防眩サンバイザー'][0]; sv = [r for r in json.load(open(D0 + 'new_products_sales_1127_1129_0833_raw.json'))['rows'] if 'サンバイザー' in r[0] and r[1][:10] == '2026-11-29']
P(f"サンバイザーの今日（11/29 08:33 まで・途中）: 広告費 {z(v[4]):,}・クリック {z(v[6])}・カート（Meta）{z(v[8])}・注文 {sum(int(r[2]) for r in sv)}件")
open(D0 + 'record_moves_1129.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
