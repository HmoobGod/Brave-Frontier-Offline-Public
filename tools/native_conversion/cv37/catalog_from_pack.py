#!/usr/bin/env python3
"""Inventory admitted CV27 client assets. Destination binding requires actual source-client paths."""
import hashlib,json,sys,zipfile,pathlib
PIN='8ad54dfaf30f4a6f59edbead0771ed13e5ff14d84d3857ce7888a1791039347c'
def inventory(pack):
    with open(pack,'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=PIN:raise ValueError('wrong CV27 pack')
    with zipfile.ZipFile(pack) as z:
        if z.testzip() is not None:raise ValueError('corrupt archive')
        seen=set();entries=[]
        for item in z.infolist():
            if not item.filename.startswith('game_content/'):continue
            target=item.filename[len('game_content/'):]
            if item.is_dir() or not target.startswith(('content/','mst/')) or not all(p and p not in ('.','..') and all(c.isascii() and (c.isalnum() or c in '._-') for c in p) for p in target.split('/')) or target in seen or not 0<item.file_size<=64*1024*1024:raise ValueError('unsafe asset entry')
            seen.add(target);data=z.read(item);entries.append({'url':'https://bf-offline.invalid/'+target,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'leaf':target.rsplit('/',1)[-1]})
        if len(entries)!=3:raise ValueError('unexpected pack coverage')
        return {'pack_sha256':PIN,'destination_binding':'unconfigured: must come from authorized source client','entries':sorted(entries,key=lambda e:e['url'])}
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('usage: catalog_from_pack.py CV27.zip NEW_inventory.json')
    result=inventory(sys.argv[1]);p=pathlib.Path(sys.argv[2]);
    with p.open('x') as out:json.dump(result,out,indent=2);out.write('\n')
