# -*- coding: utf-8 -*-
"""12/04 定例のスクリプトを前の日の分から作る（日付の文字だけ +1日。その日だけの文は後で直す）"""
from shift_day import shift
DAYS = {'1201', '1202', '1203'}
P = [('o1202/prep_1202.py', 'o1203/prep_1203.py'), ('fix1201ad.py', 'fix1202ad.py'), ('append1202.py', 'append1203.py'), ('w1202.py', 'w1203.py'),
     ('o1202/snap_1203.py', 'o1203/snap_1204.py'), ('an1203.py', 'an1204.py'), ('moves1203.py', 'moves1204.py'), ('o1202/day_1202.py', 'o1203/day_1203.py'),
     ('o1202/prod_1203.py', 'o1203/prod_1204.py'), ('o1202/mix_1203.py', 'o1203/mix_1204.py'), ('o1202/deep_1203.py', 'o1203/deep_1204.py')]
for a, b in P:
    s = open(a, encoding='utf-8').read(); t = shift(s, DAYS)
    open(b, 'w', encoding='utf-8').write(t); print(b, len(t))
