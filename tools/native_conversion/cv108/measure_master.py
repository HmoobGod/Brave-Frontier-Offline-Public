#!/usr/bin/env python3
"""Read-only measurement of pinned private master data, not a fabricated gameplay reply."""
import argparse,base64,hashlib,json,math,pathlib,subprocess,zipfile
p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('out');a=p.parse_args();out=pathlib.Path(a.out);out.mkdir(exist_ok=True,parents=True)
archive=pathlib.Path(a.archive);assert hashlib.sha256(archive.read_bytes()).hexdigest()=='c79ddecc011032ae488fe1ba55946692bde8256dfd31a5d12e066f125589a06a'
rows={};details=[]
with zipfile.ZipFile(archive) as z:
 for file,key in [('achievement_trade_mst','82CcMZhp'),('achievement_subject_mst','H9ATfJ38'),('achievement_deliver_rate_mst','1tJiqKgZ')]:
  b=z.read('mst/'+file+'.json');v=json.loads(b);assert list(v)==[key];rows.update(v);details.append({'file':file,'rows':len(v[key]),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
plain=json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode();# Synthetic key, no player credentials. Same AES/PKCS padding and encoding shape as pinned server.
enc=subprocess.run(['openssl','enc','-aes-128-ecb','-K','00000000000000000000000000000000'],input=plain,stdout=subprocess.PIPE,check=True).stdout
wire=json.dumps({'F4q6i9xe':{'Hhgi79M1':'YPBU7MD8','aV6cLn3v':'---'},'a3vSYuq2':{'Kn51uR4Y':base64.b64encode(enc).decode()}},separators=(',',':')).encode();assert len(wire)>8*1024**2 and len(wire)<16*1024**2
(out/'private_size_fixture.json').write_bytes(wire);rec={'source_archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'tables':details,'master_only_compact_json_bytes':len(plain),'cipher_bytes':len(enc),'master_only_fixture_envelope_bytes':len(wire),'old_limit':8*1024**2,'new_limit':16*1024**2,'fixture_note':'Synthetic key and master-only fields, not actual handler output or player data. The pinned handler serializes typed master rows and player state; actual size and device acceptance pending.'};(out/'size_audit.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec,indent=2))
