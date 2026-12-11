#!/usr/bin/env python3
"""CV70: expand immutable original DLC without changing previous resource IDs."""
import pathlib, sys, subprocess
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv69/prepare.py'),str(out)],check=True)
def edit(name,old,new):
    p=out/name; s=p.read_text(); assert s.count(old)==1,(name,old,s.count(old)); p.write_text(s.replace(old,new))
# Exact combined private package, old 927 catalog rows byte-for-byte first.
edit('DlcSupplement.java','c50151127b80f0477ad1c80ee8d8ec6909df7f6d22a9cf9542d6fe3a265ed7c0','d46f2b8ad1d495b539806e0aaf040c4d4247f03e0c8a032cdb2561b97037adc0')
edit('DlcSupplement.java','6b628bdbf03cb7340bff137140945860e326bf1065ac81f7badfe035d74e8f94','56dedc63550cdcad4af783cdf9172270a7e2b0ffb844916ab004baa722842bdb')
edit('DlcSupplement.java','SIZE=5934556L, EXPANDED=6271121L','SIZE=36802373L, EXPANDED=46307559L')
edit('DlcSupplement.java','FILES=927','FILES=4555, PREVIOUS_FILES=927, CATALOG_BYTES=541812')
edit('DlcSupplement.java','DIR="cv69-dlc"','DIR="cv70-dlc"')
edit('DlcSupplement.java','(ContentCatalog.leaf(name)&&(name.startsWith("content/_dlcbundle/")||name.startsWith("content/Randall/")))','ContentCatalog.leaf(name)')
edit('DlcSupplement.java','"cv69-"','"cv70-"')
edit('DlcSupplement.java','"cv69-stage-"','"cv70-stage-"')
# The only new URL paths admitted are exact names from a pinned immutable catalog.
# The original root alias rules, methods, origins and query policy are unchanged.
edit('ContentCatalog.java','byte[] bytes=bounded(catalog,CATALOG_CAP);','byte[] bytes=bounded(catalog,DlcSupplement.CATALOG_BYTES);\n        if(bytes.length!=DlcSupplement.CATALOG_BYTES)throw new IOException("supplement catalog length");')
edit('ContentCatalog.java','String[] row=line.split("\\t",-1);\n            if(row.length!=3||!leaf(row[0])||!DlcSupplement.allowed(row[0])','if(list.size()==318+DlcSupplement.PREVIOUS_FILES)prior="";\n            String[] row=line.split("\\t",-1);\n            if(row.length!=3||!leaf(row[0])||!DlcSupplement.allowed(row[0])')
edit('RuntimeSupport.java','PASS content: 1245 original content paths admitted including full archived DLC and Randall; native acceptance not assumed','PASS content: 4873 original content paths admitted including expanded original UI resources; native acceptance not assumed')
# Reuse the existing two-input staging flow. Old CV69 supplement remains private and untouched.
for name in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
    p=out/name;s=p.read_text()
    for old,new in [('org.bravefrontier.cv69dlc','org.bravefrontier.cv70dlc'),('69001','70001'),('CV69.1','CV70.1'),('CV69 — Original DLC and Home','CV70 — Expanded original DLC and Home'),('CV69 DLC supplement','CV70 expanded DLC supplement'),('START: CV69 original','START: CV70 original'),('BF Offline CV69 DLC','BF Offline CV70 DLC'),('CV69 Independent DLC','CV70 Independent DLC'),('BF_CV69_Original_DLC_Test.apk','BF_CV70_Expanded_DLC_Test.apk')]:
        s=s.replace(old,new)
    p.write_text(s)
print('CV70: 4873 exact original content paths, CV69 IDs retained, pinned combined supplement')
