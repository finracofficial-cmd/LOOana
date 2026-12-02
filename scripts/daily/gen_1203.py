# -*- coding: utf-8 -*-
"""12/03 定例のスクリプトを前の日の分から作る（日付の文字だけ +1日。その日だけの文は後で直す）"""
from shift_day import shift
DAYS = {'1130', '1201', '1202'}
P = [('o1201/prep_1201.py', 'o1202/prep_1202.py'), ('fix1130ad.py', 'fix1201ad.py'), ('append1201.py', 'append1202.py'), ('w1201.py', 'w1202.py'),
     ('o1201/snap_1202.py', 'o1202/snap_1203.py'), ('an1202.py', 'an1203.py'), ('moves1202.py', 'moves1203.py'), ('o1201/day_1201.py', 'o1202/day_1202.py'),
     ('o1201/prod_1202.py', 'o1202/prod_1203.py'), ('o1201/mix_1202.py', 'o1202/mix_1203.py'), ('o1201/deep_1202.py', 'o1202/deep_1203.py')]
for a, b in P:
    s = open(a, encoding='utf-8').read(); t = shift(s, DAYS)
    open(b, 'w', encoding='utf-8').write(t); print(b, len(t))
