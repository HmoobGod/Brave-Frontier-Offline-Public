#!/usr/bin/env python3
"""Verify full signed payload against pinned plan and unsigned core (no runtime claim)."""
import pathlib,sys,hashlib,zipfile,importlib.util,json
from large_classic import validate_classic

def require(ok,message):
 if not ok:raise ValueError(message)

def verify(parent,shell,base,dlc,index,archives,signed):
 spec=importlib.util.spec_from_file_location('cv73_package',parent);p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
 shell,base,dlc,index,archives,a=map(pathlib.Path,(shell,base,dlc,index,archives,signed));pins=p.plan(base,dlc,index,archives)
 metadata=[];counts={'payloads':0,'shell_members':0,'payloads_over_2GiB':0,'archive_bytes_over_2GiB':0,'total':0}
 with zipfile.ZipFile(a) as z,zipfile.ZipFile(shell) as s:
  names=z.namelist();require(len(names)==len(set(names)),"duplicate APK member");require(set(n for n in names if not n.endswith('/'))=={i.filename for i in s.infolist() if not i.is_dir()}|{n for n,_,_,_ in pins},"APK membership mismatch")
  for i in s.infolist():
   if i.is_dir():continue
   j=z.getinfo(i.filename);require((i.file_size,i.CRC,i.compress_type)==(j.file_size,j.CRC,j.compress_type),"shell member metadata changed")
   with s.open(i) as x,z.open(j) as y:require(p.digest(x)==p.digest(y),"shell member SHA changed")
   counts['shell_members']+=1
  for name,path,size,h in pins:
   i=z.getinfo(name)
   with z.open(i) as f:require(i.file_size==size and i.compress_type==zipfile.ZIP_STORED and p.digest(f)==h,"embedded payload SHA mismatch")
   counts['payloads']+=1
   if i.header_offset>=2**31:counts['payloads_over_2GiB']+=1;counts['archive_bytes_over_2GiB']+=size
   metadata.append({'name':name,'size':size,'sha256':h,'header_offset':i.header_offset,'date_time':i.date_time,'create_system':i.create_system,'external_attr':i.external_attr})
  counts['total']=len(names);manifest_sha=hashlib.sha256(z.read('AndroidManifest.xml')).hexdigest()
 with a.open('rb') as f:sha=p.digest(f)
 return {'bytes':a.stat().st_size,'sha256':sha,'classic_eocd':validate_classic(a),'counts':counts,'manifest_sha256':manifest_sha,'payload_metadata':metadata}
if __name__=='__main__':print(json.dumps(verify(*sys.argv[1:]),indent=2))
