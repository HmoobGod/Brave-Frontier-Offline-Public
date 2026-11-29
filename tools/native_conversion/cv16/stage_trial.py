#!/usr/bin/env python3
"""CV16 private diagnostic staging: source records only, no user saves or release admission."""
import argparse,collections,datetime,hashlib,json,pathlib,re,shutil,zipfile,io,base64
P=pathlib.Path

def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def require(v,msg):
 if not v:raise ValueError(msg)
def readj(p):
 def uniq(pairs):
  d={}
  for k,v in pairs:
   require(k not in d,'duplicate JSON key');d[k]=v
  return d
 return json.loads(p.read_bytes(),object_pairs_hook=uniq)
def rows(d):
 require(len(d)==1,'single wrapper required');r=next(iter(d.values()));require(isinstance(r,list),'row list required');return r
# Source blob identities are checked before any candidate is installed.
PINS={'gacha_effects.original.json':'cd4ed2a5622f9c6dd26bf91ed51ab970c307a6d5','gacha.original.json':'bd838bcf6abd314931944a4b8bcb12163972828e','legacy/npc.json':'7fe63d75217f1f4117359bef37418879a3ad9d38','legacy/general_event.json':'c2406f526b26d8a1ee253c75feebad06549dd132','legacy/gift.json':'7e2c9df490fb78637b6a320ef9f9b2ca7460c770','legacy/interactive_banner_info.json':'a0231530c8db340d3f2c2c740624dc3576068bb1','legacy/resummon_gacha.json':'6f0ee7e03284215fddb166a6e8505bb1b4e4ffe7','legacy/summon_tickets_v2.json':'b6a4c233de6a5f8d63b462bbb3877c4d7be67e80','legacy/url.json':'eacd8b25374d3b3de6a1d2b02716176738b56b1b','legacy/video_ad_info.json':'481eb3fa35b10494cdb9f9ceff3c32ffae9e4df0','legacy/video_ad_region.json':'eb130247c4587a348439e8b0683dc73a96c8bac7','legacy/video_ads_slot_game_info.json':'5c391b6aeff2b028434d7455cbb3d4e6e890a203','legacy/challenge.json':'1db4afcf24bca8c4c050efa7a3239e62274aa561','legacy/challenge_hr.json':'44fdde554b3182104e606276b8b34daf7137a3a2','legacy/challenge_mvp.json':'1ff2d255ec5436c5144430de5be625e83fe577f5','legacy/challenge_rank_reward.json':'2db622e6605c859590a39f9ef544fa828d674472','legacy/TEMP_daily_tasks.json':'e49cc2c6dc085fc82a2a4dab67455af4d2c9a829','legacy/TEMP_daily_tasks_bonus.json':'0eb011082c033bd9668038f19ebba57a35665dc7','legacy/TEMP_daily_tasks_prizes.json':'9c10e6752aadb836f611ca34d45e3e09e8d48e1b'}
MAP={'npc':'npc','general_event':'general_event','gift':'gift_item','interactive_banner_info':'interactive_banner_info','resummon_gacha':'resummon_gacha','summon_tickets_v2':'summon_ticket_v2','url':'url','video_ad_info':'video_ad_info','video_ad_region':'video_ad_region','video_ads_slot_game_info':'video_ad_slot_game_info','challenge':'challenge','challenge_hr':'challenge_hr','challenge_mvp':'challenge_mvp','challenge_rank_reward':'challenge_rank_reward','TEMP_daily_tasks':'daily_task','TEMP_daily_tasks_bonus':'daily_task_bonus','TEMP_daily_tasks_prizes':'daily_task_prize'}
# Compare wrappers with the current C++ source, fields with the current KDL or reviewed frontier-hunter definitions.
SPECS={'npc':('hV5vWu6C','npc','NpcMst'),'general_event':('Md9gG3c0','event','GeneralEventMst'),'gift':('Bm1WNDQ0','gift','GiftItemMst'),'interactive_banner_info':('B8lchAPr','banner','InteractiveBannerInfoMst'),'resummon_gacha':('da3qD39b','gacha','ResummonGachaMst'),'summon_tickets_v2':('hE1d083b','gacha','SummonTicketV2Mst'),'url':('At7Gny2V','url','UrlMst'),'video_ad_info':('j129kD6r','slots','VideoAdInfo'),'video_ad_region':('bpD29eiQ','slots','VideoAdRegion'),'video_ads_slot_game_info':(None,'slots','VideoAdsSlotGameInfo'),'TEMP_daily_tasks':('k23D7d43','daily_task','DailyTaskMst'),'TEMP_daily_tasks_bonus':(None,'daily_task','DailyTaskBonusMst'),'TEMP_daily_tasks_prizes':('a739yK18','daily_task','DailyTaskPrizeMst'),'gacha':('5Y4GJeo3','gacha','GachaMst'),'gacha_effect':('Pf97SzVw','gacha','GachaEffectMst')}
FH={'challenge':('mQC4s5ka','c5yZnpB4 MHx05sXt','qA7M9EjP SzV0Nps7 7S5tL21M 1JZuvmo7 4nq0Zoau 6dWR3qrQ','qp37xTDh Xoj83HJn T5KjuN1d jSI1aCJ9 jsRoN50z'),'challenge_hr':('h09mEvDR','Sv80kL5r h6V4weL2 30Kw4WBa TdDHf59J wJsB35iH','','37moriMq'),'challenge_mvp':('nUmaEC41','c5yZnpB4 9w5e3ZJB j28VNcUW','','h6V4weL2 58LRVS1i KP3t9sfZ'),'challenge_rank_reward':('P8V71kbw','N1b6SUW4 c5yZnpB4 9w5e3ZJB u7Ijep5o 4BtYr6Eg 30Kw4WBa TdDHf59J wJsB35iH','','37moriMq WDUyI85C')}
def fields(path,cls):
 s=re.sub(r'/\*.*?\*/','',path.read_text(),flags=re.S);m=re.search(r'^json\s+'+cls+r'\s*\{([\s\S]*?)^\}',s,re.M);require(m,'missing schema '+cls);out={}
 for f in re.finditer(r'^\s*field\s+\w+\s+type\s*=\s*("[^"]+"|\S+)[^\n]*\{([\s\S]*?)^\s*\}',m[1],re.M):
  k=re.search(r'^\s*key\s+"([^"]+)"',f[2],re.M);require(k,'missing wire key');out[k[1]]=(f[1].strip('"'),bool(re.search(r'optional\s+#true',f[2])))
 require(len(out)==len(re.findall(r'^\s*field\s+',m[1],re.M)),cls+' incomplete schema parse');return out

def valid(v,t):
 if t=='str':return isinstance(v,str)
 if t=='datetime':
  if not isinstance(v,str):return False
  try:datetime.datetime.strptime(v,'%Y-%m-%d %H:%M:%S');return True
  except ValueError:return False
 if t=='bool::str':return v in ('0','1')
 if t=='bool::int':return type(v)==int and v in (0,1)
 m=re.fullmatch(r'([iu])(32|64)::(str|int)',t)
 if m:
  if m[3]=='str':
   if not isinstance(v,str) or not re.fullmatch(r'-?\d+',v):return False
   v=int(v)
  elif type(v)!=int:return False
  b=int(m[2]);return (-2**(b-1)<=v<2**(b-1)) if m[1]=='i' else 0<=v<2**b
 raise ValueError('unhandled '+t)

def validate(d,spec,wrapper):
 r=[d] if wrapper is None else rows(d);require(wrapper is None or list(d)==[wrapper],'wrapper mismatch');issues=collections.Counter()
 for x in r:
  require(isinstance(x,dict),'row is not object')
  for k in x.keys()-spec.keys():issues['unknown:'+k]+=1
  for k,(t,opt) in spec.items():
   if k not in x:
    if not opt:issues['missing:'+k]+=1
   elif not (opt and x[k] is None) and not valid(x[k],t):issues['type:'+k]+=1
 return len(r),dict(issues)

def localization(z,name):
 n='sgtext_'+name
 with zipfile.ZipFile(io.BytesIO(z.read('content/sgtext/'+n+'.zip'))) as zz:raw=zz.read(n+'.csv')
 result={}
 for line in base64.b64decode(b''.join(raw.split()),validate=True).decode('utf-8-sig').splitlines():
  if not re.match(r'^MST_[A-Z0-9_]+\^',line):continue
  k,v,*_=line.split('^');require(k not in result or result[k]==v,'ambiguous localization');result[k]=v
 return result

def main():
 a=argparse.ArgumentParser();a.add_argument('--sources',type=P,required=True);a.add_argument('--parent',type=P,required=True);a.add_argument('--cv08',type=P,required=True);a.add_argument('--sgtext',type=P,required=True);a.add_argument('--out',type=P,required=True);x=a.parse_args();s=x.sources;out=x.out
 for n,h in PINS.items():require(blob((s/n).read_bytes())==h,'source blob mismatch '+n)
 require(sha(x.cv08.read_bytes())=='ff6413b8be420b8d2e34abbe3ab70232afafcb98542d0e7b732782e71c004da9','CV08 hash mismatch');require(sha(x.sgtext.read_bytes())=='4dccce4eeb6a89cc0cf5718badff7af95046c891882e42c05c6eaca81f9d6285','sgtext hash mismatch')
 require(not out.exists(),'output exists');require((x.parent/'CV11_STARTUP_CANDIDATE.json').is_file(),'CV11 receipt missing');shutil.copytree(x.parent,out,ignore=shutil.ignore_patterns('save','scratch'));(out/'save').mkdir();(out/'scratch').mkdir()
 report={'scope':'Private disposable native-startup candidate, not Global gameplay parity or release admission','tables':{},'localized':{},'removed_urls':0}
 def install(n,d,count,issues,src,notes=''):
  entry={'rows':count,'issues':issues,'source_sha256':sha(src),'notes':notes};report['tables'][n]=entry
  if issues:return
  p=out/'mst'/(n+'_mst.json');require(not p.exists(),'refuse overwrite '+p.name);b=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode();p.write_bytes(b);entry['output_sha256']=sha(b)
 for n in ('gacha_effect','gacha',*MAP):
  path=s/('gacha_effects.original.json' if n=='gacha_effect' else 'gacha.original.json' if n=='gacha' else 'legacy/'+n+'.json');raw=path.read_bytes();d=readj(path);notes=''
  if n=='gacha_effect':
   for r in rows(d):require(re.fullmatch(r'\d+\.0+',r['ug9xV4Fz']),'nonintegral weight');r['ug9xV4Fz']=str(int(r['ug9xV4Fz'].split('.')[0]))
   notes='Exact whole-number weights, textual representation only.'
  if n=='gacha':notes='Historical legacy gate catalog, locale and live-event parity unresolved.'
  if n=='url':
   # Diagnostic only; disable external schemes, leave actual local-relative routes unchanged.
   for r in rows(d):
    for k,v in r.items():
     if k!='ut3nd0yV' and isinstance(v,str) and re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:',v):r[k]='';report['removed_urls']+=1
   notes='External links disabled for offline diagnostic; original raw table retained.'
  if n in SPECS:w,k,cls=SPECS[n];schema=fields(s/'schemas'/(k+'.kdl'),cls)
  else:
   w,i,dt,st=FH[n];schema={k:(t,False) for keys,t in [(i,'i32::str'),(dt,'datetime'),(st,'str')] for k in keys.split()}
  if n=='summon_tickets_v2':
   # Current optional fields permit absence. Preserve absence semantics for legacy nulls.
   removed=0
   for r in rows(d):
    for k in list(r):
     if r[k] is None and schema.get(k,('',False))[1]:del r[k];removed+=1
   notes=f'Optional nulls omitted: {removed}; legacy catalog, locale unresolved.'
  count,issues=validate(d,schema,w);install(MAP.get(n,n),d,count,issues,raw,notes)
 with zipfile.ZipFile(x.cv08) as cv,zipfile.ZipFile(x.sgtext) as sg:
  maps={n:localization(sg,n) for n in ['help_32','info_23','soundDataName_15','soundDataDescription_15']}
  for n in ['information','help','help_sub','sound']:
   matches=[p for p in cv.namelist() if p.endswith('/'+n+'_mst.json')];require(len(matches)==1,'ambiguous CV08 file');raw=cv.read(matches[0]);d=json.loads(raw);changes=0;unmapped=[]
   for r in rows(d):
    for field,k,m in ([('v4QT2gbL',f"MST_HELP_TOPIC_{r['v9dyS8fi']}_NAME",'help_32')] if n=='help' else [('gLUNSs24',f"MST_HELP_SUBTOPIC_{r['v9dyS8fi']}_{r['meg8fhr1']}_NAME",'help_32')] if n=='help_sub' else [('1ziVyEI9',f"MST_INFO_{r['K89GWSY1']}_DESCRIPTION",'info_23')] if n=='information' else [('xIRA58fC',f"MST_SOUNDDATA_{r['k7Lf0jTt']}_NAME",'soundDataName_15'),('qp37xTDh',f"MST_SOUNDDATA_{r['k7Lf0jTt']}_DESCRIPTION",'soundDataDescription_15')]):
     if not re.search('[\u3040-\u30ff\u3400-\u9fff]',r[field]):continue
     if k not in maps[m] and n=='information':
      ks=[v for v in maps[m] if v.startswith('MST_INFO_'+r['K89GWSY1']) and v.endswith('_DESCRIPTION')];k=ks[0] if len(ks)==1 else k
     if k in maps[m] and maps[m][k]:r[field]=maps[m][k];changes+=1
     else:unmapped.append(k)
   report['localized'][n]={'changed':changes,'unmapped':unmapped};install(n,d,len(rows(d)),{},raw,'CV08 validated reference; matched original English labels only, unresolved rows retained for private diagnostic.')
 # The actual CV16 trace stopped at the original multi-platform BannerInfo.
 # Preserve parent and write a separate Android-only diagnostic copy.
 bp=out/'mst/banner_info_mst.json';raw=bp.read_bytes();require(sha(raw)=='2f85ea5a5677e3a2a2bb4c67d9256c763f6918d39cad7d974a638452ddc12da1','banner pin mismatch');b=json.loads(raw);require(list(b)==['Pk5F1vhx'] and len(rows(b))==32,'banner shape');eligible=[];cleared=0;null_params=0
 for r in rows(b):
  if '2' not in r['aL70hVYQ'].split(','):continue
  r['aL70hVYQ']='2'
  if r.get('LM34kfVC') is None:r.pop('LM34kfVC',None)
  if r.get('t5R47iwj') is None:r['t5R47iwj']='';null_params+=1
  if re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:',r['jsRoN50z']):r['jsRoN50z']='';cleared+=1
  eligible.append(r)
 require(len(eligible)==30,'Android eligible row count');b['Pk5F1vhx']=eligible
 data=json.dumps(b,ensure_ascii=False,separators=(',',':')).encode();bp.write_bytes(data);report['banner_android_diagnostic']={'original_sha256':sha(raw),'output_sha256':sha(data),'android_rows':30,'excluded_nonandroid':2,'external_links_disabled':cleared,'null_params_to_empty':null_params}
 (out/'CV16_STAGE_RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:{'rows':v['rows'],'issues':v['issues']} for k,v in report['tables'].items()},indent=2));print('localization',report['localized'])
if __name__=='__main__':main()
