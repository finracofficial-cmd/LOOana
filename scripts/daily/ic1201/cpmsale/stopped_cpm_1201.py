# -*- coding: utf-8 -*-
"""12/01 ユーザー「cpm問題で撤退した商品も下がったタイミングで再投稿すれば復活する可能性はある？」
①止めた商品ごとに、最初の14日（広告を出した日）↔ 止める前の最後の14日で CPM・クリック率・クリック1回 を比べ、
  クリック1回が上がった分のうち CPM の分の割合を出す。同じ2つの期間の「店のほかの広告」（両方の期間に出ていたキャンペーン）の CPM の変化も並べる。
②出し直し（広告を出さない日が 3日以上あいたあと再開）の前後で、CPM が下がっていた回とそうでない回の結果（売上÷広告費）を並べる。
入力: meta_camp_daily_0201_1130_raw.json（Meta キャンペーン×日）・data/daily/daily_sales.csv（Shopify 商品別売上・6/29〜）"""
import json, csv, math, datetime as dt
from collections import defaultdict
W = '/home/user/LOOana/scripts/daily/ic1201/cpmsale/'; B = '/home/user/LOOana/data/daily/'
s = json.load(open(W + 'meta_camp_daily_0201_1130_raw.json'))['data']['data'].split('\n')[1:]
C = defaultdict(lambda: [0.0, 0.0, 0.0])
for l in s:
    l = l.strip()
    if not l: continue
    head, c, i, k = l.rsplit(',', 3); d, camp = head.split(',', 1)
    v = C[(camp, d)]; v[0] += float(c); v[1] += float(i); v[2] += 0 if k == 'null' else float(k)
camps = sorted({c for c, _ in C})
sales = defaultdict(float)
for r in csv.DictReader(open(B + 'daily_sales.csv', encoding='utf-8')): sales[(r['name'], r['date'])] += float(r['gross']) - float(r['disc'])
# 商品 → Meta のキャンペーン名（先頭が一致するもの）と Shopify の短い名前
P = {  # 止めた商品（夏物は別）。キーはキャンペーン名の頭
    '高見えレザーヘッドレストフック': '高見えレザーヘッドレストフック', '2WAYシートボックス': '2WAYシートボックス',
    '伸縮ワックス洗車ブラシ': '伸縮ワックス洗車ブラシ', '姿勢サポートチェア': '姿勢サポートチェア', 'バランスケアスリッパ': 'バランスケアスリッパ',
    'ナノバブルシャワーヘッド': 'ナノバブルシャワーヘッド', 'ポータブルヒートシーラー': 'ポータブルヒートシーラー', 'ムダ毛シェーバー': 'ムダ毛シェーバー',
    'UV歯ブラシ除菌器': 'UV歯ブラシ除菌器', 'ディスペンサー': '壁掛けディスペンサー', 'むくみ取りかっさ': 'むくみ取りかっさ', '健康サンダル': '健康サンダル',
    'もちふわ肉球サンダル': 'もちふわ肉球サンダル', 'マグネットドアクッション': 'マグネットドアクッション', '携帯電動シェーバー': '携帯電動シェーバー',
    'コードレスダブルミスト加湿器': 'コードレスダブルミスト加湿器', '偏光・調光サングラス': '偏光・調光サングラス', '保温プレート': '保温プレート',
}
SUMMER = {'形状記憶日傘': '形状記憶日傘', '4WAY 取り付けOK 小型瞬間冷却ハンディファン': '4WAY', '害虫ブロッカー': '害虫ブロッカー', '接触冷感UVパーカー': '接触冷感UVパーカー'}
def series(key):
    cs = [c for c in camps if c.startswith(key)]
    if key == '携帯電動シェーバー': cs = [c for c in cs]          # v2 も含む
    dd = defaultdict(lambda: [0.0, 0.0, 0.0])
    for c in cs:
        for (cc, d), v in C.items():
            if cc == c:
                for j in range(3): dd[d][j] += v[j]
    return cs, {d: v for d, v in dd.items() if v[0] > 300}
def tot(dd, ds):
    return [sum(dd[d][j] for d in ds) for j in range(3)]
def market(ds_a, ds_b, exclude):
    """両方の期間に表示 2,000 以上・クリック 20 以上のほかのキャンペーン: 前の CPM を後の表示で重みづけ"""
    nf = df = nb = 0.0; used = 0
    for c in camps:
        if c in exclude: continue
        a = [0.0, 0.0, 0.0]; b = [0.0, 0.0, 0.0]
        for d in ds_a:
            v = C.get((c, d))
            if v: a = [a[j] + v[j] for j in range(3)]
        for d in ds_b:
            v = C.get((c, d))
            if v: b = [b[j] + v[j] for j in range(3)]
        if a[1] < 2000 or b[1] < 2000 or a[2] < 20 or b[2] < 20: continue
        used += 1; nf += b[1] * a[0] / a[1]; df += b[1]; nb += b[0]
    return (nb / df) / (nf / df) if used else None, used
def sr(name, ds, dd):
    if min(ds) < '2026-06-29': return None
    a = sum(dd[d][0] for d in ds); return sum(sales[(name, d)] for d in ds) / a if a else None
out = []
def O(x=''): print(x); out.append(x)
O('■ ① 止めた商品: 最初の14日 → 止める前の最後の14日（広告を出した日だけ）')
O('   CPM｜クリック率｜クリック1回｜クリック1回の上がり分のうち CPM の分｜店のほかの広告の CPM（同じ2つの期間・同じキャンペーンどうし）｜売上÷広告費')
rows = []
for key, name in list(P.items()) + list(SUMMER.items()):
    cs, dd = series(key); ds = sorted(dd)
    if len(ds) < 20: continue
    first, last = ds[:14], ds[-14:]
    a = tot(dd, first); b = tot(dd, last)
    cpm = (b[0] / b[1]) / (a[0] / a[1]); ctr = (b[2] / b[1]) / (a[2] / a[1]); cpc = cpm / ctr
    share = math.log(cpm) / math.log(cpc) if abs(math.log(cpc)) > 0.02 else float('nan')
    mk, used = market(first, last, set(cs))
    s1 = sr(name, first, dd); s2 = sr(name, last, dd)
    tag = '（夏物）' if key in SUMMER else ''
    mtxt = f"{mk:.2f}倍（{used}本）" if mk else '比べられる広告なし'
    srt = f"{s1:.2f} → {s2:.2f}" if s1 and s2 else '（6/29 より前を含む）'
    O(f"  {name}{tag}: {first[0][5:]}〜 → 〜{last[-1][5:]}｜CPM {a[0]/a[1]*1000:,.0f} → {b[0]/b[1]*1000:,.0f}（{cpm:.2f}倍）｜クリック率 {a[2]/a[1]*100:.2f}% → {b[2]/b[1]*100:.2f}%（{ctr:.2f}倍）｜クリック1回 {a[0]/a[2]:.0f} → {b[0]/b[2]:.0f}円（{cpc:.2f}倍）｜CPM の分 {share*100:.0f}%｜ほかの広告 {mtxt}｜売上÷広告費 {srt}")
    rows.append((name, key in SUMMER, cpm, ctr, cpc, share, mk))
st_ = [r for r in rows if not r[1] and r[4] > 1.05]
cpm_led = [r for r in st_ if r[5] >= 0.5]
O(f"  夏物を除く {len([r for r in rows if not r[1]])}商品のうち、クリック1回が上がっていたのは {len(st_)}商品。そのうち上がり分の半分以上が CPM だったのは {len(cpm_led)}商品: " + '・'.join(f"{r[0]}（CPM {r[2]:.2f}倍・ほかの広告 {r[6]:.2f}倍）" if r[6] else f"{r[0]}（CPM {r[2]:.2f}倍）" for r in cpm_led))
O()
O('■ ② 出し直し（3日以上あけて再開）: 止める前の最後の7日 → 再開後の最初の7日（広告を出した日だけ）')
rel = []
for key, name in list(P.items()) + list(SUMMER.items()):
    cs, dd = series(key); ds = sorted(dd)
    for j in range(1, len(ds)):
        gap = (dt.date.fromisoformat(ds[j]) - dt.date.fromisoformat(ds[j - 1])).days
        if gap < 4: continue
        pre = ds[max(0, j - 7):j]; post = ds[j:j + 7]
        if len(pre) < 3 or len(post) < 2: continue
        a = tot(dd, pre); b = tot(dd, post)
        if a[2] < 20 or b[2] < 10: continue
        cpm = (b[0] / b[1]) / (a[0] / a[1]); ctr = (b[2] / b[1]) / (a[2] / a[1]); cpc = cpm / ctr
        s1 = sr(name, pre, dd); s2 = sr(name, post, dd)
        mk, used = market(pre, post, set(cs))
        rel.append((name, ds[j], gap - 1, len(post), cpm, ctr, cpc, s1, s2, mk))
        srt = f"{s1:.2f} → {s2:.2f}" if s1 is not None and s2 is not None else '（6/29 より前を含む）'
        mtxt = f"{mk:.2f}倍（{used}本）" if mk else '—'
        O(f"  {name} {ds[j][5:]}（{gap-1}日あけて・後 {len(post)}日）: CPM {cpm:.2f}倍・クリック率 {ctr:.2f}倍・クリック1回 {cpc:.2f}倍｜店のほかの広告の CPM {mtxt}｜売上÷広告費 {srt}")
lo = [r for r in rel if r[4] <= 0.95 and r[7] is not None]; hi = [r for r in rel if r[4] > 0.95 and r[7] is not None]
def summ(L):
    if not L: return '—'
    up = sum(1 for r in L if r[8] >= r[7]); return f"{len(L)}回・売上÷広告費が止める前以上 {up}回・後の中央値 {sorted(r[8] for r in L)[len(L)//2]:.2f}"
O(f"  CPM が止める前より 5% 以上安かった出し直し: {summ(lo)}")
O(f"  そうでない出し直し: {summ(hi)}")
mlo = [r for r in rel if r[9] and r[9] <= 0.95 and r[7] is not None]; mhi = [r for r in rel if r[9] and r[9] > 0.95 and r[7] is not None]
O(f"  店のほかの広告の CPM が止める前より 5% 以上安い時期に出し直した回: {summ(mlo)}（" + '・'.join(f"{r[0]} {r[1][5:]}" for r in mlo) + '）')
O(f"  そうでない時期に出し直した回: {summ(mhi)}")
O(f"  クリック率が止める前より上がった出し直し（1.05倍以上）: " + '・'.join(f"{r[0]} {r[1][5:]}（{r[5]:.2f}倍）" for r in rel if r[5] >= 1.05))
open(W + 'stopped_cpm_1201.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
