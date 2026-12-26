# -*- coding: utf-8 -*-
"""note の原稿（data/note/note-NN-*.txt）の検査。使い方: python3 scripts/note/check_note.py <材料フォルダ> <番号> [<番号> …]
材料フォルダ＝商品の事実をまとめた <番号>.txt。原稿の画像の行は「［画像1］」。"""
import sys, re, glob, difflib, json, os
SRC = sys.argv[1]; NG = 0
BAN = ['No.1', 'No1', 'ナンバーワン', '累計', '顧客満足', '満足度', '一生モノ', '一生もの', '限定', 'セール', '本日終了', '在庫限り', '最安', '最強', '絶対', '必ず', '100%', '100％', '全車種', 'どんな車でも', 'どんなお車でも', '治る', '治療', '治し', '痩せ', 'レビュー', '口コミ', '完全に', '効果があり', '改善し', '予防', '万能', 'すべて解決', '返金', '返品', '割引', 'OFF']
titles = []
for f in glob.glob(os.path.join(SRC, '..', 'api', 'p*.json')):
    titles += [c['name'] for c in json.load(open(f))['data']['contents']]
for no in sys.argv[2:]:
    e = []; fs = glob.glob(f'data/note/note-{no}-*.txt'); m = open(os.path.join(SRC, no + '.txt'), encoding='utf-8').read()
    if len(fs) != 1: print(no, 'NG 原稿が', len(fs), '本'); NG += 1; continue
    s = open(fs[0], encoding='utf-8').read(); name = re.search(r'商品のフルネーム: (.+)', m).group(1).strip()
    if fs[0] != re.search(r'原稿の保存先: (\S+)', m).group(1): e.append('ファイル名が違う')
    for k in ('【タイトル】', '【見出し画像】', '【本文】', '【ハッシュタグ】'):
        if s.count(k) != 1: e.append(k + ' が1つでない')
    if e: print(no, 'NG', e); NG += 1; continue
    t = s.split('【タイトル】')[1].split('【')[0].strip(); hi = s.split('【見出し画像】')[1].split('【')[0].strip()
    b = s.split('【本文】')[1].split('【ハッシュタグ】')[0].strip(); tg = s.split('【ハッシュタグ】')[1].strip()
    plain = re.sub(r'https?://\S+|［画像\d+］|\s', '', b)
    if not 1350 <= len(plain) <= 2700: e.append(f'本文の字数 {len(plain)}（1,350〜2,700）')
    if not 18 <= len(t) <= 62: e.append(f'題の字数 {len(t)}')
    for w in BAN:
        if w in t + b + tg: e.append('使わない言葉: ' + w)
    if 'LOOTY公式noteです' not in b: e.append('「LOOTY公式noteです」が無い')
    if name not in b: e.append('商品のフルネームが本文に無い')
    if name in t or 'LOOTY' in t: e.append('題に商品名・LOOTY が入っている（悩みから書く）')
    want = re.findall(r'(https://looty-japan\.com/\S+)', m)[:2]; got = re.findall(r'https?://\S+', b)
    if sorted(want) != sorted(got): e.append('リンクが材料の2本と違う')
    im = re.findall(r'^［画像(\d+)］$', b, re.M); n = len(re.findall(r'^  画像\d+: ', m, re.M))
    if not 2 <= len(im) <= 3 or len(set(im)) != len(im) or any(int(x) > min(n, 4) for x in im): e.append(f'本文の画像の行 {im}（2〜3枚・画像1〜{min(n,4)}）')
    if not re.match(r'^画像[1-4]$', hi.split('\n')[0]) or int(hi[2]) > n: e.append('【見出し画像】の1行目は「画像N」')
    if b.count('\n■') < 4: e.append('見出し（■）が4つ未満')
    if not 4 <= len(re.findall(r'#\S+', tg)) <= 8: e.append('ハッシュタグの数')
    z = str.maketrans('０１２３４５６７８９．', '0123456789.'); M = m.translate(z).replace(',', '')
    nums = set(re.findall(r'\d+(?:\.\d+)?', re.sub(r'https?://\S+|［画像\d+］|(?m:^\d+\. )', '', b).translate(z).replace(',', '')))
    bad = sorted(x for x in nums if x not in set(re.findall(r'\d+(?:\.\d+)?', M)) and x not in ('1', '2', '3', '4', '5'))
    if bad: e.append('材料に無い数字: ' + ','.join(bad))
    ms = re.sub(r'\s', '', m); k = 32; hit = [plain[i:i + k] for i in range(0, max(0, len(plain) - k), 8) if plain[i:i + k] in ms]
    if hit: e.append('公式ブログの文をそのまま写している: ' + hit[0])
    near = max(titles, key=lambda x: difflib.SequenceMatcher(None, x, t).ratio()) if titles else ''
    r = difflib.SequenceMatcher(None, near, t).ratio()
    if r > 0.55: e.append(f'公開済みの題と似ている（{r:.2f}）: {near}')
    if e: NG += 1
    print(no, 'NG ' + ' ／ '.join(e) if e else f'OK 本文{len(plain)}字・画像{im}・題の近さ{r:.2f}｜{t}')
sys.exit(1 if NG else 0)
