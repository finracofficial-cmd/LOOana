# -*- coding: utf-8 -*-
"""12/02 ユーザー「なんで長く売れた商品のクリック率は下がるの？フリークエンシーそんなふえてないけど」
入力: Meta（キャンペーン別・到達人数は期間内で重複なし）
  reach_cum_0501_*.json＝5/1 からその日までの累計／reach_m_*.json＝その月だけ
月ごとの「前の月までに届いたことのある人」＝その月に届いた人 −（累計の増えた分＝その月に初めて届いた人）"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
def load(f):
    d = json.load(open(D + f, encoding='utf-8'))['data']['data'].split('\n')[1:]
    out = {}
    for r in d:
        c = r.strip().split(',')
        out[c[1]] = dict(reach=int(c[2]), imp=int(c[3]), clk=int(c[4]), cost=int(c[5]))
    return out
cum = {e: load(f'reach_cum_0501_{e}_raw.json') for e in ('0831', '0930', '1031', '1201')}
mon = {'9月': load('reach_m_0901_0930_raw.json'), '10月': load('reach_m_1001_1031_raw.json'), '11/1〜12/1': load('reach_m_1101_1201_raw.json')}
prev = {'9月': '0831', '10月': '0930', '11/1〜12/1': '1031'}; end = {'9月': '0930', '10月': '1031', '11/1〜12/1': '1201'}
days = {'9月': 30, '10月': 31, '11/1〜12/1': 31}
L = []; P = L.append
P('■ 長く売れた3本: 月ごとの クリック率・1人あたりの表示回数（その月の中）・その月に届いた人のうち「前の月までに届いたことのある人」')
for c in ('伸縮ガラスクリーナー', 'W固定スマホ車載ホルダー', 'ナノガラス脱毛パッド'):
    P(f'  {c}')
    for m in mon:
        x = mon[m].get(c)
        if not x: continue
        before = cum[prev[m]].get(c, {'reach': 0})['reach']; after = cum[end[m]][c]['reach']
        new = after - before; old = x['reach'] - new
        P(f"    {m}: 広告費/日 {x['cost']/days[m]:,.0f}・表示 {x['imp']:,}・届いた人 {x['reach']:,}（1人 {x['imp']/x['reach']:.2f}回）・クリック率 {x['clk']/x['imp']*100:.2f}%・前に届いたことのある人 {old:,}（{old/x['reach']*100:.0f}%）・初めての人 {new:,}")
    t = cum['1201'][c]; P(f"    5/1〜12/1 の通算: 届いた人 {t['reach']:,}・表示 {t['imp']:,}（1人 {t['imp']/t['reach']:.2f}回）")
    if c == 'W固定スマホ車載ホルダー':
        a = cum['0831'][c]; P(f"    （8月 参考: 広告費/日 {a['cost']/31:,.0f}・クリック率 {a['clk']/a['imp']*100:.2f}%・1人 {a['imp']/a['reach']:.2f}回）")
open(D + 'ctr_decay_1202.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
