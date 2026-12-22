# 会話の記録から、7日（12/15〜12/21）の「商品 × 注文の印（utm_campaign）」の取得を保存する（集計だけ・お客さんの情報は含まない）
import json
TR='/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54.jsonl'
WANT='toolu_0112YzM45CHzjK5X3VMCWKo9'
q=t=None
for l in open(TR,encoding='utf-8'):
    if WANT not in l: continue
    d=json.loads(l)
    for x in (d.get('message') or {}).get('content') or []:
        if not isinstance(x,dict): continue
        if x.get('type')=='tool_use' and x['id']==WANT: q=x['input']['query']
        if x.get('type')=='tool_result' and x.get('tool_use_id')==WANT:
            c=x['content']; t=c if isinstance(c,str) else ''.join(y.get('text','') for y in c if isinstance(y,dict))
i=t.index('{"data"'); d,_=json.JSONDecoder().raw_decode(t[i:])
json.dump({'query':q,'data':d['data']},open('shop_split_1215_1221_raw.json','w',encoding='utf-8'),ensure_ascii=False)
