# -*- coding: utf-8 -*-
"""11/29 14:0x「インソール準備中になってたけど公開されたってこと？平気？予算消化できてる？」の確認。
① 今の状態（14:01 の直読）と、13:52 の直読からの違い
② 今日の変更履歴（14:01 の取得）
③ 今日の時間別の広告費を、日予算が同じ 12,000円の日（11/26〜28）と同じ時刻で並べる
入力: direct_insole_v3_1401_raw.json・direct_insole_v3_1352_raw.json・meta_history_1129utc_1401_raw.json・meta_hourly_insole_1122_1129_1401_raw.json・data/budget-snapshots.csv"""
import json, os, csv, collections, datetime
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
JST = datetime.timezone(datetime.timedelta(hours=9))
out = []
def P(s=''): print(s); out.append(s)
def flat(o, pre=''):
    d = {}
    if isinstance(o, dict):
        for k, v in o.items(): d.update(flat(v, pre + '/' + k))
    elif isinstance(o, list):
        for i, v in enumerate(o): d.update(flat(v, pre + f'[{i}]'))
    else: d[pre] = o
    return d
n = json.load(open(D0 + 'direct_insole_v3_1401_raw.json'))['data']['data']['results'][0]; o = json.load(open(D0 + 'direct_insole_v3_1352_raw.json'))['data']['data']['results'][0]
ag = n['ad_groups'][0]; ad = ag['ads'][0]
P(f"■ ① 快適マジックインソール v3 の今の状態（14:01 の直読）")
P(f"  キャンペーン {n['status']}・配信 {n['platform_details']['delivery_status']}／広告セット {ag['status']}・配信 {ag['delivery_status']}・日予算 {ag['daily_budget']:,}／広告A {ad['status']}・審査 {ad['review']['status']}・配信 {ad['delivery_status']}")
a = flat(o); b = flat(n); diff = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k) and 'image_urls' not in k]
P(f"  13:52 の直読との違い（画像の URL を除く {len(set(a) | set(b))}項目）: {len(diff)}項目 {diff}")
assert not diff and ad['review']['status'] == 'APPROVED' and ad['delivery_status'] == 'ACTIVE' and ag['delivery_status'] == 'ACTIVE'
H = json.load(open(D0 + 'meta_history_1129utc_1401_raw.json'))['data']['data']['results']['platform_change_list']
P(f"\n■ ② 今日の変更履歴（14:01 の取得）: {len(H)}件。インソール v3 の広告A（52585861144012）の分:")
for r in sorted(H, key=lambda r: r['timestamp']):
    if r['campaign_id'] == '52585861144012':
        t = datetime.datetime.fromisoformat(r['timestamp'].replace('+0000', '+00:00')).astimezone(JST)
        P(f"  {t.strftime('%H:%M:%S')} {r['change_values']['old_value']} → {r['change_values']['new_value']}（{'Meta' if r['actor_name'] == 'Meta' else 'ユーザーのアカウント・' + r['application_name']}）")
last = max(datetime.datetime.fromisoformat(r['timestamp'].replace('+0000', '+00:00')).astimezone(JST) for r in H)
P(f"  いちばん新しい記録は {last.strftime('%H:%M')}。処理待ち〜承認までは 2分11秒。広告セット・キャンペーンの停止や予算の変更の記録は 0件")
# ③ 消化
C = collections.defaultdict(dict); I = collections.defaultdict(dict)
for l in json.load(open(D0 + 'meta_hourly_insole_1122_1129_1401_raw.json'))['data']['data'].split('\n')[1:]:
    l = l.strip()
    if not l: continue
    r = next(csv.reader([l])); C[r[0]][int(r[1][:2])] = int(r[3]); I[r[0]][int(r[1][:2])] = int(r[4])
B = {}
for r in csv.reader(open('data/budget-snapshots.csv', newline='')):
    if r and r[1] == '快適マジックインソール' and r[2] == '快適マジックインソール v3': B[r[0]] = int(r[3])
bud = lambda d: B.get(d + 'a', B[d]) if d == '2026-11-26' else B[d]   # 11/26 は 00:25 に 15,000 → 12,000
days = ['2026-11-26', '2026-11-27', '2026-11-28', '2026-11-29']
assert all(bud(d) == 12000 for d in days) and ag['daily_budget'] == 12000
P(f"\n■ ③ 広告費（日予算が 12,000円の日・14:01 の取得・今日の 13時台は取り込み途中の可能性）")
P(f"  {'日':<7}{'0〜12時台':>10}{'日予算比':>8}{'13時台':>8}{'表示':>6}{'終日':>9}{'日予算比':>8}")
for d in days:
    s12 = sum(C[d].get(h, 0) for h in range(13)); full = sum(C[d].values()) if d != '2026-11-29' else None
    P(f"  {d[5:]:<7}{s12:>12,}{s12 / bud(d):>10.0%}{C[d].get(13, 0):>10,}{I[d].get(13, 0):>8}" + (f"{full:>11,}{full / bud(d):>10.0%}" if full else f"{'—':>11}{'—':>10}"))
t12 = sum(C['2026-11-29'].get(h, 0) for h in range(13)); prev = [sum(C[d].get(h, 0) for h in range(13)) for d in days[:3]]
P(f"  0〜12時台: 今日 {t12:,}円（日予算の {t12 / 12000:.0%}）・前の3日 {min(prev):,}〜{max(prev):,}円（{min(prev) / 12000:.0%}〜{max(prev) / 12000:.0%}）→ {'範囲の中' if min(prev) <= t12 <= max(prev) else '範囲の外'}。前の3日の終日は日予算の {min(sum(C[d].values()) for d in days[:3]) / 12000:.0%}〜{max(sum(C[d].values()) for d in days[:3]) / 12000:.0%}")
p13 = [C[d][13] for d in days[:3]]; p13w = [C[d][13] for d in sorted(C) if d != '2026-11-29']
P(f"  13時台: 今日 {C['2026-11-29'][13]:,}円・表示 {I['2026-11-29'][13]}（13:58 の取得では 289円・112）／前の3日 {min(p13):,}〜{max(p13):,}円・11/22〜28 の7日 {min(p13w):,}〜{max(p13w):,}円")
P(f"  → 13時台は今のところ少なめ。取り込みが終わっていない分と、13:35〜13:37 の再審査の分のどちらかは、まだ分けられない（14時台の数字が出れば分かる）")
open(D0 + 'pace_insole_1129.txt', 'w').write('\n'.join(out) + '\n')
