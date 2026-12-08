#!/usr/bin/env python3
"""Derive CV62 from the immutable CV60 pack and one exact private archive file."""
import hashlib, pathlib, sys, zipfile
BASE='97666c1f2823f35c3c09afda2edc7d8c3753643d50c83633bf7868f6843c075f'
LAYOUT='ea6450552bec2f77c1f3b5f03365bc0346ded25cd7a933c564fe712fcc95f633'
NAME='game_content/content/_dlcbundle/layout_user_create.csv'
def sha(b):return hashlib.sha256(b).hexdigest()
def main(base,layout,out):
 assert sha(base.read_bytes())==BASE
 b=layout.read_bytes();assert len(b)==164 and sha(b)==LAYOUT
 assert not out.exists()
 with zipfile.ZipFile(base) as a,zipfile.ZipFile(out,'w') as z:
  assert len(a.namelist())==699 and len(set(a.namelist()))==699 and a.testzip() is None and NAME not in a.namelist()
  for i in a.infolist():z.writestr(i,a.read(i),compresslevel=6)
  i=zipfile.ZipInfo(NAME,(2026,12,8,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b,compresslevel=6)
 with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as z:
  assert len(z.namelist())==700 and z.testzip() is None and all(a.read(n)==z.read(n) for n in a.namelist()) and z.read(NAME)==b
  print('CV62 pack',out.stat().st_size,sum(i.file_size for i in z.infolist()),sha(out.read_bytes()),'700 entries; 699 unchanged')
if __name__=='__main__':main(*(pathlib.Path(s) for s in sys.argv[1:]))
