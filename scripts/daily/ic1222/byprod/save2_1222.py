# 追加で取った分（2商品の日×年代・配信面、ページの日×広告・端末×入口）を会話の記録から保存する
import json, os
D=os.path.dirname(os.path.abspath(__file__))+'/'
T='/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54.jsonl'
want={'75a321de1b1bd7b958cf8c3caf3abb1ec7db9c6f939fc8d6f3c2770b15b69998':'meta_beauty_day_age_1104_1222_raw.json',
      '26a020ab25a14f37a0954617a291679384d526167b3f2dba7cbd978bb408eba8':'meta_beauty_place_1125_1213_raw.json',
      '1142ebdef25df7ccc7454f0bb19b752f3f475c5b5b7587c25ba6d7a62decc9f1':'meta_beauty_place_1215_1222_raw.json'}
dec=json.JSONDecoder(); got=set(); shop={}
def walk(o):
    if isinstance(o,str):
        i=o.find('{"success"')
        while i>=0:
            try:
                d,_=dec.raw_decode(o[i:]); x=d.get('data') or {}; s=x.get('schedule_id')
                if s in want and x.get('data'): json.dump(d,open(D+want[s],'w',encoding='utf-8'),ensure_ascii=False); got.add(s)
            except Exception: pass
            i=o.find('{"success"',i+10)
        for key in ('{"data":{"n":{"parseErrors"','{"data":{"o":{"parseErrors"'):
            i=o.find(key)
            if i>=0:
                d,_=dec.raw_decode(o[i:])
                for k,v in d['data'].items(): shop[k]=v['tableData']['rows']
    elif isinstance(o,dict): [walk(v) for v in o.values()]
    elif isinstance(o,list): [walk(v) for v in o]
for l in open(T,encoding='utf-8'):
    if any(k in l for k in want) or 'session_device_os' in l and 'high-end-nose' in l or '"6982375685008"' in l or '6982375685008' in l and 'parseErrors' in l:
        try: walk(json.loads(l))
        except Exception as e: pass
print(len(got),'/',len(want),{k:len(v) for k,v in shop.items()})
json.dump(shop,open(D+'shop_beauty_1125_1222_raw.json','w',encoding='utf-8'),ensure_ascii=False)
