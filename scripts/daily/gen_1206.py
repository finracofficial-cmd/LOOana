# -*- coding: utf-8 -*-
"""12/06 定例のスクリプトを前の日の分から作る（日付の文字だけ +1日。その日だけの文は後で直す）"""
from shift_day import shift
DAYS = {'1203', '1204', '1205'}
P = [('o1204/prep_1204.py', 'o1205/prep_1205.py'), ('fix1203ad.py', 'fix1204ad.py'), ('append1204.py', 'append1205.py'), ('w1204.py', 'w1205.py'),
     ('o1204/snap_1205.py', 'o1205/snap_1206.py'), ('an1205.py', 'an1206.py'), ('moves1205.py', 'moves1206.py'), ('o1204/day_1204.py', 'o1205/day_1205.py'),
     ('o1204/prod_1205.py', 'o1205/prod_1206.py'), ('o1204/mix_1205.py', 'o1205/mix_1206.py'), ('o1204/deep_1205.py', 'o1205/deep_1206.py'),
     ('o1204/ad_ctr_1205.py', 'o1205/ad_ctr_1206.py'), ('o1204/wow_1205.py', 'o1205/wow_1206.py')]
for a, b in P:
    s = open(a, encoding='utf-8').read(); t = shift(s, DAYS)
    open(b, 'w', encoding='utf-8').write(t); print(b, len(t))
