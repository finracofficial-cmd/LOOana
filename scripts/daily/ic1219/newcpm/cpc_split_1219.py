# 12/19 09時台 ユーザー「数字で説明して？ぜんぶcpm？」
# 新しい広告の「1人呼ぶ値段 ÷ ほかの広告の1人呼ぶ値段」を、見せる値段（相手の分・同じ相手の中）と押す割合（相手の分・同じ相手の中）に分ける
# 1人呼ぶ値段 = 1,000回見せる値段 ÷（1,000 × 押す割合）なので、比は 見せる値段の比 ÷ 押す割合の比
import json, collections, math, csv, io
d = json.load(open('meta_ad_agegender_1219_0924_raw.json'))['data']['data'].splitlines()[1:]
R = []
for row in csv.reader(io.StringIO('\n'.join(x.strip() for x in d))):
    camp, adset, adn, aid, age, g = row[:6]
    f = lambda x: 0.0 if x == 'null' else float(x)
    R.append(dict(camp=camp, id=aid, seg=(age, g), c=f(row[6]), i=f(row[7]), k=f(row[8])))
NEW = {'52593676978812': '伸縮ガラスクリーナー sabu 3',
       '52593672799012': 'クリアビューレインガードフィルム v2 - コピー 広告B',
       '52593667485212': '高見えレザードアポケット v2 広告B',
       '52593663466412': '快適マジックインソール v4-2 広告C',
       '52593614127212': 'ソーラー充電式トランクセンサーライト',
       '52593610209012': '油膜除去＆撥水ガラスクリーナー',
       '52593388039812': 'ポータブルヒートシーラー v3'}
REF = {'52574893796212': '伸縮ガラスクリーナー sabu 広告A',
       '52565416390412': '伸縮ガラスクリーナー 主 広告A',
       '52592594340212': '快適マジックインソール v4-2 広告B',
       '52592748447212': '高見えレザードアポケット v2 広告A'}
base = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for r in R:
    if r['id'] in NEW or 'カタログ' in r['camp']: continue
    b = base[r['seg']]; b[0] += r['c']; b[1] += r['i']; b[2] += r['k']
BC = sum(b[0] for b in base.values()); BI = sum(b[1] for b in base.values()); BK = sum(b[2] for b in base.values())
cpm0, ctr0, cpc0 = BC / BI * 1000, BK / BI, BC / BK
out = [f"今日 0時〜09:2x（途中の数字）。ほかの広告（出して3日以内とカタログを除く）: 1,000回 {cpm0:,.0f}円 ÷ 押す人 {ctr0*1000:.1f}人 ＝ 1人 {cpc0:.0f}円",
       "1人呼ぶ値段の比 ＝ 見せる値段の比（相手の分 × 同じ相手の中）÷ 押す割合の比（相手の分 × 同じ相手の中）",
       "「見せる値段の割合」＝ 1人呼ぶ値段の上がり（対数）のうち、見せる値段で説明できる分。100%超＝押す割合はむしろ良く、見せる値段だけで高い",
       "広告｜1人呼ぶ値段（比）｜見せる値段の比 ＝ 相手 × 同じ相手の中｜押す割合の比 ＝ 相手 × 同じ相手の中｜見せる値段の割合｜クリック数と1人の値段の幅（±2σ）"]
def show(aid, lab):
    rows = [r for r in R if r['id'] == aid]
    c = sum(r['c'] for r in rows); i = sum(r['i'] for r in rows); k = sum(r['k'] for r in rows)
    ec = sum(r['i'] * base[r['seg']][0] / base[r['seg']][1] for r in rows if base[r['seg']][1])
    ek = sum(r['i'] * base[r['seg']][2] / base[r['seg']][1] for r in rows if base[r['seg']][1])
    cpm_r = (c / i * 1000) / cpm0; cpm_mix = (ec / i * 1000) / cpm0; cpm_in = c / ec
    ctr_r = (k / i) / ctr0; ctr_mix = (ek / i) / ctr0; ctr_in = k / ek
    cpc_r = cpm_r / ctr_r
    share = math.log(cpm_r) / math.log(cpc_r) if abs(math.log(cpc_r)) > 1e-9 else float('nan')
    lo, hi = max(k - 2 * math.sqrt(k), 0.5), k + 2 * math.sqrt(k)
    out.append(f"{lab}｜{c/k:.0f}円（×{cpc_r:.2f}）｜×{cpm_r:.2f} ＝ ×{cpm_mix:.2f} × ×{cpm_in:.2f}｜×{ctr_r:.2f} ＝ ×{ctr_mix:.2f} × ×{ctr_in:.2f}｜{share:.0%}｜{k:.0f}クリック・{c/hi:.0f}〜{c/lo:.0f}円")
out.append('■ 出したばかりの広告'); [show(a, l) for a, l in NEW.items()]
out.append('■ 前からある広告（参考）'); [show(a, l) for a, l in REF.items()]
open('cpc_split_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))

# 追記: 年代の分（見せる値段と押す割合で打ち消し合う）と、同じ相手の中の分を分け、「見せる値段だけふつうだったら」「押す割合だけふつうだったら」の1人呼ぶ値段を出す
def pois_le(k, lam):
    return sum(math.exp(-lam) * lam ** j / math.factorial(j) for j in range(int(k) + 1))
def pois_ge(k, lam):
    return 1 - pois_le(k - 1, lam) if k > 0 else 1.0
out2 = ['', '■ 年代の分と同じ相手の中の分（1人呼ぶ値段の比 ＝ 年代の分 × 同じ相手の中の見せる値段 ÷ 同じ相手の中の押す割合）',
        '広告｜年代の分（見せる値段 ÷ 押す割合）｜同じ相手の中: 見せる値段｜押す割合（同じ相手並みなら何クリック → 実際・偶然でこの差以上になる確率）｜見せる値段だけ同じ相手並みなら｜押す割合だけ同じ相手並みなら']
for aid, lab in list(NEW.items()) + list(REF.items()):
    rows = [r for r in R if r['id'] == aid]
    c = sum(r['c'] for r in rows); i = sum(r['i'] for r in rows); k = sum(r['k'] for r in rows)
    ec = sum(r['i'] * base[r['seg']][0] / base[r['seg']][1] for r in rows if base[r['seg']][1])
    ek = sum(r['i'] * base[r['seg']][2] / base[r['seg']][1] for r in rows if base[r['seg']][1])
    mix = ((ec / i * 1000) / cpm0) / ((ek / i) / ctr0)
    p = pois_le(k, ek) if k < ek else pois_ge(k, ek)
    out2.append(f"{lab}｜×{mix:.2f}（×{(ec/i*1000)/cpm0:.2f} ÷ ×{(ek/i)/ctr0:.2f}）｜×{c/ec:.2f}｜×{k/ek:.2f}（{ek:.1f} → {k:.0f}・{p:.0%}）｜{ec/k:.0f}円｜{c/ek:.0f}円")
open('cpc_split_1219.txt', 'a', encoding='utf-8').write('\n'.join(out2) + '\n'); print('\n'.join(out2))
