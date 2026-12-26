# -*- coding: utf-8 -*-
"""data/note/note-0*.txt（note 用の原稿）から、note の「インポート」で読み込めるファイルを作る。
note のインポートは WXR 形式（WordPress の書き出し・.xml・UTF-8）と MT 形式（Movable Type・.txt）の2つ。取り込んだ記事は下書きになる。
出力: data/note/import/note-import-wxr-<日付>.xml・note-import-mt-<日付>.txt・あとで手で足すもの（ハッシュタグ・見出し画像の案）の一覧
使い方: python3 scripts/note/build_note_import.py <原稿の日付> [記事の日付]
  2026-12-03 … note-01〜09（12/03 の原稿・画像なし）
  2026-12-26 2026-12-27 … note-10〜33（ファイル名の終わりが 2026-12-26 の原稿）。本文の「［画像2］」の行に、
  data/note/note-images-<原稿の日付>.json の画像（公式ストアの商品画像の URL）を入れる"""
import re, glob, sys, html, datetime, email.utils, xml.dom.minidom, os, json
DAY = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
PUB = sys.argv[2] if len(sys.argv) > 2 else DAY   # 記事に付ける日付（過去の日付だと note の新着に出ない）
OUT = 'data/note/import/'
# 並べる順（あとの記事ほど新しい時刻＝note では上に来る）。おすすめの出す順の逆
ORDER = ['03', '02', '08', '01', '07', '09', '06', '05', '04']
# 12/26 の分: いま広告を出している商品 → 年末の掃除・洗車 → 冬の物 → 通年（先に出したいものから書いて、逆にする）
FIRST = '27 28 32 12 30 29 23 10 13 15 11 24 25 20 14 26 18 31 33 19 21 16 17 22'.split()
IM = {}
if DAY == '2026-12-26':
    ORDER = FIRST[::-1]; IM = json.load(open(f'data/note/note-images-{DAY}.json', encoding='utf-8'))
PIC = re.compile(r'［画像(\d)］')
def parse(f):
    s = open(f, encoding='utf-8').read()
    title = s.split('【タイトル】')[1].split('【')[0].strip()
    k = '【見出し画像】' if '【見出し画像】' in s else '【見出し画像の案】'
    image = s.split(k)[1].split('【')[0].strip() if k in s else ''
    body = s.split('【本文】')[1].split('【ハッシュタグ】')[0].strip()
    tags = s.split('【ハッシュタグ】')[1].strip() if '【ハッシュタグ】' in s else ''
    return title, image, body, tags
def link(t):   # 元の文字（エスケープ前）を受け取り、URL はリンクに・それ以外はエスケープして返す
    parts = re.split(r'(https?://\S+)', t)
    return ''.join(f'<a href="{html.escape(x, quote=True)}">{html.escape(x)}</a>' if re.match(r'https?://', x) else html.escape(x) for x in parts)
def to_html(body, no=''):
    out = []; ul = []; para = []
    def flush():
        nonlocal ul, para
        if ul: out.append('<ul>' + ''.join(f'<li>{x}</li>' for x in ul) + '</ul>'); ul = []
        if para: out.append('<p>' + '<br>'.join(para) + '</p>'); para = []
    for raw in body.split('\n'):
        l = raw.rstrip()
        if not l.strip(): flush(); continue
        m = PIC.fullmatch(l.strip())
        if m:
            flush(); u, alt = IM[no]['imgs'][int(m.group(1)) - 1]; u += ('&' if '?' in u else '?') + 'width=1200'
            out.append(f'<figure><img src="{html.escape(u, quote=True)}" alt="{html.escape(alt, quote=True)}"></figure>'); continue
        if l.startswith('■'):
            flush(); out.append('<h2>' + html.escape(l.lstrip('■').strip()) + '</h2>'); continue
        if l.startswith('・'):
            if para: flush()
            ul.append(link(l[1:].strip())); continue
        if ul: flush()
        para.append(link(l.strip()))
    flush()
    return '\n'.join(out)
arts = {}
for f in sorted(glob.glob(f'data/note/note-[1-9][0-9]-*-{DAY}.txt') if IM else glob.glob('data/note/note-0[1-9]-*.txt')):
    no = os.path.basename(f)[5:7]; arts[no] = (os.path.basename(f)[:-4],) + parse(f)
assert sorted(arts) == sorted(ORDER), sorted(arts)
base = datetime.datetime.fromisoformat(PUB + 'T10:30:00+09:00')
items = []; mt = []; memo = []
for i, no in enumerate(ORDER):
    slug, title, image, body, tags = arts[no]; h = to_html(body, no); dt = base + datetime.timedelta(minutes=i)
    assert ']]>' not in h and ']]>' not in title
    gmt = dt.astimezone(datetime.timezone.utc)
    items.append(f'''  <item>
    <title><![CDATA[{title}]]></title>
    <link>https://looty-japan.com/?note={slug}</link>
    <pubDate>{email.utils.format_datetime(gmt)}</pubDate>
    <dc:creator><![CDATA[looty]]></dc:creator>
    <guid isPermaLink="false">https://looty-japan.com/?note={slug}</guid>
    <description></description>
    <content:encoded><![CDATA[{h}]]></content:encoded>
    <excerpt:encoded><![CDATA[]]></excerpt:encoded>
    <wp:post_id>{9000 + int(no)}</wp:post_id>
    <wp:post_date><![CDATA[{dt.strftime('%Y-%m-%d %H:%M:%S')}]]></wp:post_date>
    <wp:post_date_gmt><![CDATA[{gmt.strftime('%Y-%m-%d %H:%M:%S')}]]></wp:post_date_gmt>
    <wp:post_modified><![CDATA[{dt.strftime('%Y-%m-%d %H:%M:%S')}]]></wp:post_modified>
    <wp:post_modified_gmt><![CDATA[{gmt.strftime('%Y-%m-%d %H:%M:%S')}]]></wp:post_modified_gmt>
    <wp:comment_status><![CDATA[closed]]></wp:comment_status>
    <wp:ping_status><![CDATA[closed]]></wp:ping_status>
    <wp:post_name><![CDATA[{slug}]]></wp:post_name>
    <wp:status><![CDATA[publish]]></wp:status>
    <wp:post_parent>0</wp:post_parent>
    <wp:menu_order>0</wp:menu_order>
    <wp:post_type><![CDATA[post]]></wp:post_type>
    <wp:post_password><![CDATA[]]></wp:post_password>
    <wp:is_sticky>0</wp:is_sticky>
  </item>''')
    mt.append(f'''AUTHOR: looty
TITLE: {title}
BASENAME: {slug}
STATUS: Publish
ALLOW COMMENTS: 0
ALLOW PINGS: 0
CONVERT BREAKS: 0
DATE: {dt.strftime('%m/%d/%Y %H:%M:%S')}
-----
BODY:
{h}
-----
EXTENDED BODY:

-----
EXCERPT:

-----
KEYWORDS:

-----
--------''')
    memo.append((no, title, tags, image))
wxr = f'''<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0"
  xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"
  xmlns:content="http://purl.org/rss/1.0/modules/content/"
  xmlns:wfw="http://wellformedweb.org/CommentAPI/"
  xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:wp="http://wordpress.org/export/1.2/">
<channel>
  <title>LOOTY note 用の記事</title>
  <link>https://looty-japan.com</link>
  <description>note に読み込むための記事</description>
  <pubDate>{email.utils.format_datetime(base.astimezone(datetime.timezone.utc))}</pubDate>
  <language>ja</language>
  <wp:wxr_version>1.2</wp:wxr_version>
  <wp:base_site_url>https://looty-japan.com</wp:base_site_url>
  <wp:base_blog_url>https://looty-japan.com</wp:base_blog_url>
  <wp:author><wp:author_id>1</wp:author_id><wp:author_login><![CDATA[looty]]></wp:author_login><wp:author_email><![CDATA[]]></wp:author_email><wp:author_display_name><![CDATA[LOOTY]]></wp:author_display_name><wp:author_first_name><![CDATA[]]></wp:author_first_name><wp:author_last_name><![CDATA[]]></wp:author_last_name></wp:author>
  <generator>https://wordpress.org/?v=6.6</generator>
{chr(10).join(items)}
</channel>
</rss>
'''
fx = OUT + f'note-import-wxr-{DAY}.xml'; fm = OUT + f'note-import-mt-{DAY}.txt'
open(fx, 'w', encoding='utf-8', newline='\n').write(wxr)
open(fm, 'w', encoding='utf-8', newline='\n').write('\n'.join(mt) + '\n')
# 検査: XML として読める・記事の数・本文が空でない・リンクの数が原稿と同じ
doc = xml.dom.minidom.parse(fx); its = doc.getElementsByTagName('item'); assert len(its) == len(ORDER)
for it, no in zip(its, ORDER):
    t = it.getElementsByTagName('title')[0].firstChild.data; c = it.getElementsByTagName('content:encoded')[0].firstChild.data
    src = arts[no][3]; pics = [l for l in src.split('\n') if PIC.fullmatch(l.strip())]
    assert c.count('<img ') == len(pics) and (not IM or len(pics) >= 2), (no, len(pics))
    src = '\n'.join(l for l in src.split('\n') if not PIC.fullmatch(l.strip())); assert '［画像' not in src, no
    assert t == arts[no][1] and len(c) > 800, (no, len(c))
    assert c.count('<a href=') == len(re.findall(r'https?://\S+', src)), (no, c.count('<a href='))
    assert c.count('<h2>') == sum(1 for l in src.split('\n') if l.startswith('■')), no
    plain = re.sub(r'\s', '', html.unescape(re.sub(r'<[^>]+>', '', c))); orig = re.sub(r'\s', '', src.replace('■', '').replace('・', ''))
    orig2 = re.sub(r'\s', '', '\n'.join(l.lstrip('■・').strip() for l in src.split('\n')))
    assert plain == orig2, (no, len(plain), len(orig2))
assert open(fm, encoding='utf-8').read().count('\n--------\n') + 1 >= len(ORDER) and open(fm, encoding='utf-8').read().count('TITLE: ') == len(ORDER)
print(fx, os.path.getsize(fx), 'bytes・記事', len(its)); print(fm, os.path.getsize(fm), 'bytes')
lines = [f'note に読み込んだあと、手で足すもの（{DAY} 作成）', 'ハッシュタグと見出し画像は、読み込みでは入りません。記事ごとに下の内容を足してください。', '']
for no, title, tags, image in (memo[::-1] if IM else sorted(memo)):
    if IM:
        n = re.match(r'画像(\d)', image).group(1); image = f"画像フォルダ「{no}-{IM[no]['name']}」の 見出し画像"
    lines += [f'【{no}】{title}', f'　ハッシュタグ: {tags}', f"　{'見出し画像' if IM else '見出し画像の案'}: {image}", '']
open(OUT + f'note-import-after-{DAY}.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print(OUT + f'note-import-after-{DAY}.txt')
