# -*- coding: utf-8 -*-
"""11/30 16:2x ユーザー「CLARITYの7日レポートでたよ」。Clarity の書き出し（11/24 0時〜11/30 16:24）を Shopify と並べる。
入力: clarity_7d_1124_1130_1624.csv（ユーザーの書き出しそのまま）・shopify_sess_1124_1130_1626_raw.json・handles_raw.json
確認用ブラウザ（計測の通信は止めた）: measure.js・m2.js（スマホでの位置）・fix.js（タイマーの script を除いたときのエラー数 → fix_check_1630.txt）"""
import csv, json, os, re, io
D = os.path.dirname(os.path.abspath(__file__)) + '/'
raw = open(D + 'clarity_7d_1124_1130_1624.csv', encoding='utf-8-sig').read()
# Clarity の書き出しは、エラー文の中の " を2つ重ねずに出すので、その1行だけ列が崩れる（"minutes" の行・改行つき）。元のファイルは触らず、読むときだけ直す
bad = 'getelementbyid("minutes")'; assert raw.count(bad) == 1
raw = raw.replace(bad, 'getelementbyid(""minutes"")')
rows = list(csv.reader(io.StringIO(raw)))
sec = {}; cur = None
for r in rows:
    if r and r[0] == 'メトリック': cur = r[1]; sec[cur] = []
    elif cur and r and r[0] == '' and len(r) > 1: sec[cur].append(r[1:])
g = lambda s, k: next(float(x[1].replace(',', '')) for x in sec[s] if x[0] == k)
out = []
def P(s=''): print(s); out.append(s)
S = {r[0][:10]: list(map(int, r[1:])) for r in json.load(open(D + 'shopify_sess_1124_1130_1626_raw.json'))['rows']}
sh = [sum(v[i] for v in S.values()) for i in range(4)]
tot = g('セッション', 'セッションの合計数'); bot = g('セッション', 'ボット セッション')
P('■ Clarity（11/24 0時〜11/30 16:24）↔ Shopify（11/24〜11/30 16:26 の取得）')
P(f'  セッション: Clarity {tot:,.0f}（うちボット {bot:,.0f}＝{bot / tot:.1%}）↔ Shopify {sh[0]:,}（Clarity ÷ Shopify {tot / sh[0]:.0%}）')
ev = {x[0]: float(x[1]) for x in sec['スマート イベント']}
P(f"  カートに入れた: Clarity {ev['カートに入れる']:,.0f} ↔ Shopify {sh[1]:,}｜チェックアウト: Clarity {ev['チェックアウト']:,.0f} ↔ Shopify（決済画面まで来た） {sh[2]:,}・購入 {sh[3]:,} → Clarity のイベントは数え漏れが大きく、買う流れの数字には使えない（決済画面の中は Clarity に映っていない形）")
P(f"  1セッションのページ数 {g('セッション別のページ数', '平均'):.2f}・スクロールの深さの平均 {g('スクロールの奥行き', '平均'):.1f}%・操作していた時間 {g('アクティブに費やした時間', 'アクティブ時間'):.0f}秒／滞在 {g('アクティブに費やした時間', '所要時間'):.0f}秒")
P('  気になる操作（セッション数・割合）: ' + '・'.join(f'{x[0]} {x[1]}（{x[2]}）' for x in sec['インサイト']))
br = {x[0]: float(x[1]) for x in sec['ブラウザー']}
P(f"  ブラウザー: Instagram の中 {br['InstagramApp'] / tot:.1%}・Facebook の中 {br['FacebookApp'] / tot:.1%}（アプリの中で見ている人 {(br['InstagramApp'] + br['FacebookApp']) / tot:.1%}）・Safari {br['MobileSafari'] / tot:.1%}・Chrome（スマホ） {br['ChromeMobile'] / tot:.1%}")
H = {n['handle']: n['title'] for n in json.load(open(D + 'handles_raw.json'))['data']['products']['nodes']}
nm = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '', 1).strip()
P('  よく見られたページ: ' + '・'.join(f"{('トップページ' if x[0].endswith('.com/') else nm(H[x[0].split('/products/')[-1]]))} {int(x[1]):,}" for x in sec['上位のページ']))
js = sec['JavaScript エラー']; tot_err = next(float(x[1]) for x in js if x[0].startswith('JavaScript エラーの合計数'))
P(f'  JavaScript エラー 合計 {tot_err:,.0f}件:')
for x in js:
    if len(x) >= 3 and x[1].replace(',', '').isdigit(): P(f'    {" ".join(x[0].split())[:80]} … {int(x[1]):,}件（{x[2]}）')
timer = sum(int(x[1]) for x in js if len(x) >= 3 and x[1].isdigit() and ('minutes' in x[0] or "setting 'textcontent'" in x[0]))
P(f'  → 「minutes」の2種類（Safari と Chrome で書き方が違うだけの同じエラー）で {timer:,}件＝{timer / tot_err:.1%}')
pf = {x[0]: x[1] for x in sec['パフォーマンスの概要']}
P(f"  表示の速さ: LCP {pf['LCP (最大の満足のいくペイント)']}（Google の「良い」は 2.5秒以内）・INP {pf['INP (次のペイントとの対話)']}（「良い」は 200ms 以内）・CLS {pf['CLS (累積レイアウト シフト)'].rstrip('s')}（「良い」は 0.1 以下）")
P('■ 確認用ブラウザ（iPhone 13 の画面・計測の通信は止めた・お店には保存していない）')
P('  ガラスクリーナーのページ（高さ 13,631px・最初の画面は上から 4.9% まで）: 価格 6.0%・カラー 7.4%・まとめ買いの枠 11.3〜12.5%・「カートに追加する」15.0%・質問欄 17.6%・説明 19.4%〜・レビューの欄 85.2%・よく一緒に購入 96.0%（m2.js・measure.js）')
P('  ナノのページ: 「カートに追加する」13.3%・説明 17.3%〜（measure.js）')
for l in open(D + 'fix_check_1630.txt', encoding='utf-8'): P('  ' + l.rstrip())
open(D + 'clarity_1130.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
