#!/usr/bin/env python3
"""Read-only DEX 035 invocation inventory. Static order, not runtime control flow."""
import argparse,hashlib,json,pathlib,struct,zipfile
P=pathlib.Path
PIN='59c1ee8ce4ec23029885e14071ff8c6896566537c20e01e97ff8422485fad27c'
CLASSES={'Lsg/gumi/bravefrontier/'+n+';' for n in ('AFApplication','BraveFrontier','BaseGameActivity','BraveFrontierJNI')} | {'Lorg/cocos2dx/lib/'+n+';' for n in ('Cocos2dxActivity','Cocos2dxHelper','Cocos2dxRenderer','Cocos2dxGLSurfaceView')}
ENTRY={'<clinit>','<init>','onCreate','onPause','onResume','onDestroy','init','onSurfaceCreated','onSurfaceChanged','onDrawFrame'}
WIDTH={0:1,1:1,2:2,3:3,4:1,5:2,6:3,7:1,8:2,9:3,**dict.fromkeys(range(0x0a,0x13),1),0x13:2,0x14:3,0x15:2,0x16:2,0x17:3,0x18:5,0x19:2,0x1a:2,0x1b:3,0x1c:2,0x1d:1,0x1e:1,0x1f:2,0x20:2,0x21:1,0x22:2,0x23:2,0x24:3,0x25:3,0x26:3,0x27:1,0x28:1,0x29:2,0x2a:3,0x2b:3,0x2c:3,**dict.fromkeys(range(0x2d,0x3e),2),**dict.fromkeys(range(0x44,0x6e),2),**dict.fromkeys(range(0x6e,0x73),3),**dict.fromkeys(range(0x74,0x79),3),**dict.fromkeys(range(0x7b,0x90),1),**dict.fromkeys(range(0x90,0xb0),2),**dict.fromkeys(range(0xb0,0xd0),1),**dict.fromkeys(range(0xd0,0xe3),2)}
class Dex:
 def __init__(self,b):
  self.b=b
  if b[:8]!=b'dex\n035\0' or self.u32(32)!=len(b) or self.u32(40)!=0x12345678:raise ValueError('unsupported DEX')
  self.strings=[]
  for i in range(self.u32(56)):
   _,off=self.uleb(self.u32(self.u32(60)+i*4));end=b.index(0,off);self.strings.append(b[off:end].decode('utf8','replace'))
  self.types=[self.strings[self.u32(self.u32(68)+4*i)] for i in range(self.u32(64))]
  self.protos=[]
  for i in range(self.u32(72)):
   _,ret,params=struct.unpack_from('<III',b,self.u32(76)+12*i)
   args=[self.types[self.u16(params+4+2*j)] for j in range(self.u32(params))] if params else []
   self.protos.append('('+''.join(args)+')'+self.types[ret])
  self.methods=[]
  for i in range(self.u32(88)):
   cls,proto,name=struct.unpack_from('<HHI',b,self.u32(92)+8*i)
   self.methods.append((self.types[cls],self.strings[name],self.protos[proto]))
 def u32(self,o):return struct.unpack_from('<I',self.b,o)[0]
 def u16(self,o):return struct.unpack_from('<H',self.b,o)[0]
 def uleb(self,o):
  n=0
  for i in range(5):
   x=self.b[o+i];n|=(x&127)<<(i*7)
   if x<128:return n,o+i+1
  raise ValueError('invalid ULEB')
 def code(self,o):
  n=self.u32(o+12);v=struct.unpack_from('<'+'H'*n,self.b,o+16);i=0;calls=[];libs=[];branches=0
  while i<n:
   x=v[i];op=x&255
   if op==0 and x:
    if x==0x100:w=4+2*v[i+1]
    elif x==0x200:w=2+4*v[i+1]
    elif x==0x300:w=4+(v[i+1]*(v[i+2]|v[i+3]<<16)+1)//2
    else:raise ValueError('unknown payload')
   else:
    if op not in WIDTH:raise ValueError('unknown opcode '+hex(op))
    w=WIDTH[op]
    if op in range(0x6e,0x73) or op in range(0x74,0x79):
     c,m,d=self.methods[v[i+1]];calls.append({'pc':i,'class':c,'method':m,'descriptor':d})
    if op in (0x1a,0x1b):
     idx=v[i+1] if op==0x1a else v[i+1]|v[i+2]<<16
     s=self.strings[idx]
     if s in ('game','gcore','crashlytics','c++_shared','libgame.so','libgcore.so','libcrashlytics.so','libc++_shared.so'):libs.append({'pc':i,'library_literal':s})
    if op in (0x28,0x29,0x2a,0x2b,0x2c) or 0x32<=op<=0x3d:branches+=1
   if w<=0 or i+w>n:raise ValueError('instruction bounds')
   i+=w
  return {'instruction_units':n,'branch_instructions':branches,'calls':calls,'library_literals':libs}
 def inspect(self):
  result=[]
  for i in range(self.u32(96)):
   o=self.u32(100)+32*i;cls=self.types[self.u32(o)]
   if cls not in CLASSES:continue
   off=self.u32(o+24)
   if not off:continue
   counts=[]
   for _ in range(4):v,off=self.uleb(off);counts.append(v)
   for _ in range(sum(counts[:2])):_,off=self.uleb(off);_,off=self.uleb(off)
   for count in counts[2:]:
    idx=0
    for _ in range(count):
     delta,off=self.uleb(off);idx+=delta;flags,off=self.uleb(off);co,off=self.uleb(off)
     c,m,d=self.methods[idx]
     if c!=cls:raise ValueError('method class mismatch')
     if co and m in ENTRY:result.append({'class':c,'method':m,'descriptor':d,**self.code(co)})
  return result

def main():
 p=argparse.ArgumentParser();p.add_argument('apk',type=P);p.add_argument('out',type=P);a=p.parse_args()
 with a.apk.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 if h!=PIN:raise ValueError('APK pin mismatch')
 with zipfile.ZipFile(a.apk) as z:b=z.read('classes.dex')
 d=Dex(b);methods=d.inspect()
 report={'scope':'private read-only static DEX invocation order, not execution; branches not evaluated','apk_sha256':h,'dex_sha256':hashlib.sha256(b).hexdigest(),'methods':methods}
 with a.out.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print('methods',len(methods),'invoke sites',sum(len(m['calls']) for m in methods))
if __name__=='__main__':main()
