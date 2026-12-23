# -*- coding: utf-8 -*-
"""12/23 12時台 ユーザー「なんで売れないんだ、カート減ったんだ？ほかのecもおなじか？何を改善したらいいんだ」
同業（Supermetrics peer_benchmarks・世界・美容/日用品 1,000社以上）と LOOTY の Meta 広告を、10/5 の週＝100 にそろえて並べる（道具で取得した値だけ）"""
import json
d=json.load(open('peer_personalcare_raw.json'))['data']
P={r['week_start']:r for r in d['weekly_trends']}; A={r['week_start']:r for r in d['account_weekly_trends']}
b='2026-10-05'; out=['週（月曜）｜1人呼ぶ値段 同業・LOOTY｜見せる値段 同業・LOOTY｜押す割合 同業・LOOTY（10/5 の週＝100）']
for w in sorted(P):
    f=lambda k:f"{P[w][k]/P[b][k]*100:.0f}・{A[w][k]/A[b][k]*100:.0f}"
    out.append(f"{w[5:]}｜{f('link_cpc_index')}｜{f('cpm_index')}｜{f('link_ctr_index')}")
for a in ('2026-10-05','2026-11-02'):
    e='2026-12-07'
    out.append(f"{a[5:]} の週 → 12-07 の週: 1人呼ぶ値段 同業 {P[e]['link_cpc_index']/P[a]['link_cpc_index']-1:+.0%} ↔ LOOTY {A[e]['link_cpc_index']/A[a]['link_cpc_index']-1:+.0%}／見せる値段 {P[e]['cpm_index']/P[a]['cpm_index']-1:+.0%} ↔ {A[e]['cpm_index']/A[a]['cpm_index']-1:+.0%}／押す割合 {P[e]['link_ctr_index']/P[a]['link_ctr_index']-1:+.0%} ↔ {A[e]['link_ctr_index']/A[a]['link_ctr_index']-1:+.0%}")
out.append('限り: 同業は世界の集計（日本だけの数字は無い）・12/7 の週まで（12/14 からはまだ出ていない）・買う割合やカートの数字は入っていない')
c0,c1=6117/107030,531/10256
out.append(f"LOOTY の平日のカートに入れる割合: 10/05〜11/29 {c0:.2%} → 12/15〜22 {c1:.2%}（{c1/c0-1:+.0%}）・今日 12:03 まで 20/595 ＝ {20/595:.2%}（{20/595/c0-1:+.0%}）")
out.append('外の資料（LOOTY のデータではない）: 37ブランドの購入率 2026/11/1〜23 は前年の同じ曜日比 真ん中 −11%（blubolt・国の記載なし）／2025/12/22〜28 の訪問数はネットショップ 249サイトで通常の週比 −16%・購入率は全業種 137サイトで年末の2週間 −12%（usermaven・ネットショップだけの購入率は無い）')
open('peer_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
