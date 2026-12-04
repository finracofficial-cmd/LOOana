# -*- coding: utf-8 -*-
"""12/05 定例のスクリプトを前の日の分から作る（日付の文字だけ +1日。その日だけの文は後で直す）"""
from shift_day import shift
DAYS = {'1202', '1203', '1204'}
P = [('o1203/prep_1203.py', 'o1204/prep_1204.py'), ('fix1202ad.py', 'fix1203ad.py'), ('append1203.py', 'append1204.py'), ('w1203.py', 'w1204.py'),
     ('o1203/snap_1204.py', 'o1204/snap_1205.py'), ('an1204.py', 'an1205.py'), ('moves1204.py', 'moves1205.py'), ('o1203/day_1203.py', 'o1204/day_1204.py'),
     ('o1203/prod_1204.py', 'o1204/prod_1205.py'), ('o1203/mix_1204.py', 'o1204/mix_1205.py'), ('o1203/deep_1204.py', 'o1204/deep_1205.py'),
     ('o1203/ad_ctr_1204.py', 'o1204/ad_ctr_1205.py'), ('o1203/wow_1204.py', 'o1204/wow_1205.py')]
for a, b in P:
    s = open(a, encoding='utf-8').read(); t = shift(s, DAYS)
    open(b, 'w', encoding='utf-8').write(t); print(b, len(t))
