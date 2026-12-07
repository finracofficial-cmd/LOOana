# -*- coding: utf-8 -*-
"""12/08 定例のスクリプトを前の日の分から作る（日付の文字だけ +1日。その日だけの文は後で直す）"""
from shift_day import shift
DAYS = {'1205', '1206', '1207'}
P = [('o1206/prep_1206.py', 'o1207/prep_1207.py'), ('fix1205ad.py', 'fix1206ad.py'), ('append1206.py', 'append1207.py'), ('w1206.py', 'w1207.py'),
     ('o1206/snap_1207.py', 'o1207/snap_1208.py'), ('an1207.py', 'an1208.py'), ('moves1207.py', 'moves1208.py'), ('o1206/day_1206.py', 'o1207/day_1207.py'),
     ('o1206/prod_1207.py', 'o1207/prod_1208.py'), ('o1206/mix_1207.py', 'o1207/mix_1208.py'), ('o1206/deep_1207.py', 'o1207/deep_1208.py'),
     ('o1206/ad_ctr_1207.py', 'o1207/ad_ctr_1208.py'), ('o1206/wow_1207.py', 'o1207/wow_1208.py'), ('o1206/save_raws_1206.py', 'o1207/save_raws_1207.py')]
for a, b in P:
    s = open(a, encoding='utf-8').read(); t = shift(s, DAYS)
    open(b, 'w', encoding='utf-8').write(t); print(b, len(t))
