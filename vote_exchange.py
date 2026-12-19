"""Private stdin/stdout exchange over the operator's existing SSH connection."""
import base64
import json
import re
import sys
import guest

def run(body):
    uid=body['id']
    if not re.fullmatch(guest.ID,uid): raise ValueError()
    with guest.db() as c:
        c.execute('BEGIN IMMEDIATE')
        if body['op']=='publish':
            if body['meta']['demo'] or body['meta']['local']: raise ValueError()
            imgs=[base64.b64decode(item,validate=True) for item in body['art']]
            if len(imgs)!=3 or any(len(img)>2500000 for img in imgs): raise ValueError()
            old=c.execute('SELECT meta,a,b,c FROM polls WHERE id=?',(uid,)).fetchone()
            if not old: guest.create_poll(c,uid,body['meta'],imgs)
            elif json.loads(old['meta'])!=body['meta'] or list(old)[1:]!=imgs: raise ValueError()
        elif body['op']=='status' and type(body.get('closed'))==bool:
            c.execute('UPDATE polls SET closed=? WHERE id=?',(int(body['closed']),uid))
        elif body['op']!='read': raise ValueError()
        return {'id':uid,'closed':guest.poll(c,uid)['closed'],'votes':guest.incoming(c,uid)}

if __name__=='__main__':
    try: print(guest.dump(run(json.load(sys.stdin))))
    except Exception: sys.exit(1)
