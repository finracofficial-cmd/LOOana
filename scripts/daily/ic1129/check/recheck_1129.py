# -*- coding: utf-8 -*-
"""11/29 13:5x「広告編集してないのにまた承認しましたってきた、本当にエラーない？それかなにが編集された」の確認。
① 今日（UTC 11/29）の変更履歴の全部（13:57 の取得）
② 2本の広告の中身を、前に読んだ記録と突き合わせる
   3WAY着る電気ブランケット（旧）広告A: 11/25 15:00 の直読 ↔ 11/29 13:55 の直読
   快適マジックインソール v3 広告A: 11/16 01:3x の記録（o1115/hook_v3_1116.txt）↔ 11/29 13:52 の直読
③ 再審査のあとも配信されているか（インソール v3・今日の時間別）
④ 保存してある変更履歴の中で、「処理待ち → 承認待ち」（広告の再審査）がどのアプリから・何と一緒に記録されてきたか
入力はすべて保存した取得結果。操作した人の名前は「ユーザー」と書く。"""
import json, os, csv, glob, re, collections, datetime
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
JST = datetime.timezone(datetime.timedelta(hours=9))
out = []
def P(s=''): print(s); out.append(s)
def jst(ts): return datetime.datetime.fromisoformat(ts.replace('+0000', '+00:00')).astimezone(JST)
def who(r): return 'Meta' if r['actor_name'] == 'Meta' else 'ユーザー'
# ① 今日の履歴
H = json.load(open(D0 + 'meta_history_1129utc_1357_raw.json'))['data']['data']['results']['platform_change_list']
NAME = {'52585386307612': '3WAY着る電気ブランケット（旧・キャンペーンは停止中）広告A', '52585861144012': '快適マジックインソール v3 広告A'}
P(f"■ ① 今日（UTC 11/29＝日本時間 09:00〜）の変更履歴（13:57 の取得）: {len(H)}件")
for r in sorted(H, key=lambda r: r['timestamp']):
    cv = r['change_values']
    P(f"  {jst(r['timestamp']).strftime('%H:%M:%S')} {NAME[r['campaign_id']]}: {cv['old_value']} → {cv['new_value']}（{r['operation']}・{who(r)}・アプリ「{r['application_name'] or '—'}」）")
assert all(r['operation'] == 'UPDATE_AD_RUN_STATUS' for r in H)
P(f"  操作の種類は全部 UPDATE_AD_RUN_STATUS（状態の移り変わり）。広告の中身の変更（UPDATE_AD_CREATIVE）・予算・停止の記録は 0件。13:37 より後の記録は 0件")
# ② 中身の突き合わせ
def flat(o, pre=''):
    d = {}
    if isinstance(o, dict):
        for k, v in o.items(): d.update(flat(v, pre + '/' + k))
    elif isinstance(o, list):
        for i, v in enumerate(o): d.update(flat(v, pre + f'[{i}]'))
    else: d[pre] = o
    return d
ja = json.load(open('scripts/daily/ic1125/blanket/direct_blanket_v1_1500_raw.json')); jb = json.load(open(D0 + 'direct_blanket_v1_1355_raw.json'))
a = flat(ja['data']['data']['results'][0]); b = flat(jb['data']['data']['results'][0])
diff = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k) and 'image_urls' not in k]
P(f"\n■ ② 3WAY着る電気ブランケット（旧）: 11/25 15:00 の直読 ↔ 11/29 13:55 の直読")
P(f"  比べた項目 {len(set(a) | set(b))}（画像の URL を除く）・違う項目 {len(diff)}: {diff}")
tv = lambda j: j['metadata']['tool_version']
S5 = json.load(open('scripts/daily/ic1125/seatbox/direct_seatbox_v2_1512_raw.json')); S8 = json.load(open('scripts/daily/ic1125/h17/direct_seatbox_v2_1846_raw.json'))
ps = lambda j: sorted(j['data']['data']['results'][0]['ad_groups'][0]['ads'][0]['platform_settings'].keys())
assert diff == ['/ad_groups[0]/ads[0]/platform_settings/multi_advertiser_ads'] and 'multi_advertiser_ads' not in ps(S5) and 'multi_advertiser_ads' in ps(S8)
P(f"  違う1項目（multi_advertiser_ads）は、読み取りの道具の版が変わって出るようになった項目: 同じ広告（シートボックス v2 広告B）で 11/25 15:12（版 {tv(S5)}）には無く 18:46（版 {tv(S8)}）からある。11/25 15:00 のブランケットの読み取りは版 {tv(ja)}・今日は {tv(jb)}")
ad = jb['data']['data']['results'][0]['ad_groups'][0]['ads'][0]; ad0 = ja['data']['data']['results'][0]['ad_groups'][0]['ads'][0]
cr = ad['creative']
P(f"  ＝広告の中身は 11/25 と同じ: creative {ad['creative_id']}（前 {ad0['creative_id']}）・動画の素材 {cr['asset_id']}・ボタン {cr['call_to_action']}・見出し {len(cr['headlines'])}本・本文 {len(cr['descriptions'])}本・審査 {ad['review']}・配信 {ad['delivery_status']}")
assert ad['creative_id'] == ad0['creative_id'] and cr['headlines'] == ad0['creative']['headlines'] and cr['descriptions'] == ad0['creative']['descriptions']
ji = json.load(open(D0 + 'direct_insole_v3_1352_raw.json')); adi = ji['data']['data']['results'][0]['ad_groups'][0]['ads'][0]; ci = adi['creative']
T = open('scripts/daily/o1115/hook_v3_1116.txt').read()
m = re.search(r'広告A（52585861144012・creative (\d+)・動画 (\S+?)＝.*?\n見出し6本: (.*?)\n本文6本: (.*?)\n', T); assert m
old_c, old_v, old_h = m.group(1), m.group(2), m.group(3).split('／')
P(f"\n■ ② 快適マジックインソール v3 広告A: 11/16 01:3x の記録 ↔ 11/29 13:52 の直読")
P(f"  creative: 11/16 {old_c} ↔ 今日 {adi['creative_id']} → {'同じ' if old_c == adi['creative_id'] else '違う'}")
P(f"  動画: 11/16 {old_v} ↔ 今日 {ci.get('video_title')}（素材 {ci['asset_id']}・出し直しの記録の素材 1061213593022114 と{'同じ' if ci['asset_id'] == '1061213593022114' else '違う'}）")
P(f"  見出し: 11/16 {len(old_h)}本 ↔ 今日 {len(ci['headlines'])}本 → 文が全部同じ: {sorted(old_h) == sorted(ci['headlines'])}")
P(f"  本文: 11/16 の記録は「6本・すべてインソールの文」（文そのものは残していない）↔ 今日 {len(ci['descriptions'])}本")
P(f"  ボタン {ci['call_to_action']}・審査 {adi['review']}・配信 {adi['delivery_status']}")
assert old_c == adi['creative_id'] and sorted(old_h) == sorted(ci['headlines'])
P(f"  creative の番号は、広告の動画・文・ボタンを変えると新しくなる（例: 11/26 のブラシ広告A・11/16 のフック v3 は編集で番号が変わった）。2本とも番号が前と同じ＝中身は変わっていない")
# ③ 配信
R = []
for l in json.load(open(D0 + 'meta_hourly_insole_1129_1358_raw.json'))['data']['data'].split('\n')[1:]:
    l = l.strip()
    if l: R.append(next(csv.reader([l])))
P(f"\n■ ③ 快適マジックインソール v3 広告A の今日の時間別（13:58 の取得・13時台は途中）")
P('  ' + '・'.join(f"{int(r[0][:2])}時 {int(r[6]):,}円" for r in R))
P(f"  広告の状態 {set(r[4] for r in R)}・審査の指摘 {set(r[5] for r in R) - {''} or 'なし'}・13時台も広告費が出ている（{int(R[-1][6]):,}円・表示 {int(R[-1][7])}）")
assert int(R[-1][0][:2]) == 13 and int(R[-1][6]) > 0
# ④ 過去の履歴の中の「処理待ち → 承認待ち」
seen = {}; 
for f in sorted(glob.glob('scripts/daily/**/meta_history*_raw.json', recursive=True)):
    try: rows = json.load(open(f))['data']['data']['results']['platform_change_list']
    except Exception: continue
    for r in rows: seen[(r['timestamp'], r.get('campaign_id'), r['operation'], json.dumps(r.get('change_values'), sort_keys=True, ensure_ascii=False))] = r
A = list(seen.values())
P(f"\n■ ④ 保存してある変更履歴（11/25〜11/29・重複を除いて {len(A)}件）")
app = collections.Counter((r['application_name'] or '—', who(r)) for r in A)
P('  アプリ別: ' + '・'.join(f"{k[0]}（{k[1]}）{v}件" for k, v in app.most_common()))
ios = collections.Counter(r['operation'] for r in A if 'iOS' in r['application_name'])
P('  iPhone の広告マネージャアプリからの記録の種類: ' + '・'.join(f"{k} {v}" for k, v in ios.most_common()))
rv = sorted([r for r in A if r['operation'] == 'UPDATE_AD_RUN_STATUS' and r['change_values'].get('new_value') == '承認待ち'], key=lambda r: r['timestamp'])
P(f"  広告が「承認待ち」になった記録 {len(rv)}件:")
for r in rv:
    t = jst(r['timestamp'])
    near = sorted({x['operation'] for x in A if x.get('campaign_id') == r['campaign_id'] and x is not r and abs((jst(x['timestamp']) - t).total_seconds()) <= 600 and x['operation'] != 'UPDATE_AD_RUN_STATUS'})
    P(f"    {t.strftime('%m/%d %H:%M')} 広告 {r['campaign_id']}・アプリ「{r['application_name']}」・前後10分の同じ広告のほかの記録: {near or 'なし'}")
P("  ＝これまでの「承認待ち」は、パソコンの広告マネージャ（Power Editor）で広告を作った・編集したときのもの。今日の2件だけが iPhone のアプリからで、中身の変更の記録を伴っていない")
P("\n■ 分かっていないこと")
P("  ・なぜ 13:17 と 13:35 に2本が再審査に入ったか（履歴に残っているのは「ユーザーのアカウント・iPhone の広告マネージャアプリから」「処理待ち → 承認待ち」だけ。何をしたときの記録かは履歴から読めない）")
P("  ・通知の文面（こちらからは見えない）")
open(D0 + 'recheck_1129.txt', 'w').write('\n'.join(out) + '\n')
