#!/usr/bin/env python3
"""CV71: exact dual-source profiles and private bundled data preparation."""
import pathlib,sys,subprocess
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv70/prepare.py'),str(out)],check=True)
def edit(name,old,new):
    p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
for name in ('OriginalProfile.java','BundledData.java'):(out/name).write_bytes((here/name).read_bytes())
p=out/'PrivateInputs.java';s=p.read_text();a=s.index('    static final String APK_SHA=');b=s.index('    static File root',a);s=s[:a]+'    static final String CERT_SHA="d1cb1c24bb5bcff5abfad348cf159a8ef1bdc6ee069ff5f7d9c82f9d2a0f4383";\n'+s[b:];p.write_text(s)
edit('PrivateInputs.java','"original-v25"','"original-client"')
edit('PrivateInputs.java','static void verifyApk(Context c,File f)throws Exception{\n        check(f.isFile()&&f.length()==APK_SIZE&&APK_SHA.equals(sha(f)),"V25 APK hash or size mismatch");','static OriginalProfile verifyApk(Context c,File f)throws Exception{\n        check(f.isFile()&&f.length()<=OriginalProfile.MAX_SIZE,"Original APK size limit");\n        OriginalProfile profile=OriginalProfile.exact(f.length(),sha(f));')
edit('PrivateInputs.java','"original certificate mismatch");\n    }','"original certificate mismatch");\n        return profile;\n    }')
edit('PrivateInputs.java','verifyApk(c,apk(r));check(!apk(r).canWrite()','OriginalProfile profile=verifyApk(c,apk(r));check(!apk(r).canWrite()')
# Both profiles require exact declared library files. No extra .so can be introduced.
p=out/'PrivateInputs.java';s=p.read_text();s=s.replace('for(int i=0;i<LIBS.length;i++)','for(int i=0;i<profile.libs.length;i++)').replace('LIBS[i]','profile.libs[i]').replace('SIZES[i]','profile.sizes[i]').replace('PINS[i]','profile.pins[i]');p.write_text(s)
edit('PrivateInputs.java','        for(int i=0;i<profile.libs.length;i++){\n            File f=', '        String[] staged=libs(r).list();check(staged!=null&&new HashSet<>(Arrays.asList(staged)).equals(new HashSet<>(Arrays.asList(profile.libs))),"unexpected staged libraries");\n        for(int i=0;i<profile.libs.length;i++){\n            File f=')
edit('PrivateInputs.java','check(total==expected,"file size mismatch");','check(expected<0||total==expected,"file size mismatch");')
edit('PrivateInputs.java','check(total<=expected,"file too large");','check(total<=(expected<0?OriginalProfile.MAX_SIZE:expected),"file too large");')
edit('PrivateInputs.java','copyReadonly(in,apk(stage),APK_SIZE);\n            verifyApk(c,apk(stage));','copyReadonly(in,apk(stage),-1);\n            OriginalProfile profile=verifyApk(c,apk(stage));')
edit('PrivateInputs.java','while(entries.hasMoreElements())check(seen.add(entries.nextElement().getName()),"duplicate original ZIP entry");','while(entries.hasMoreElements())check(seen.add(entries.nextElement().getName()),"duplicate original ZIP entry");\n                profile.verifyLibraryNames(seen);')
# Keep V25 and V26 exact pins, use original initializer; do not manually load new libraries.
edit('RuntimeSupport.java','record("PASS: unchanged original APK and native library pins");','record("PASS: unchanged original APK and native library pins; "+OriginalProfile.exact(original.length(),PrivateInputs.sha(original)).name);')
p=out/'MainActivity.java';s=p.read_text();s=s.replace('dataButton,sceneButton,crashButton,supplementButton','sceneButton,crashButton');s=s.replace('CV70 — Expanded original DLC and Home','CV71 — All-in-one offline setup');s=s.replace('Import the unchanged bfrevivedV25.apk file (do not install it).','Import the unchanged V25 (verified fallback) or V26 (experimental) APK file. Base and DLC are bundled; no ZIP imports.');s=s.replace('Import original V25 APK','Import original V25 / V26 APK');a=s.index('        dataButton=new Button');b=s.index('        engineButton=new Button',a);s=s[:a]+s[b:];s=s.replace('Create private local guest + start original client once','Launch original client (prepare bundled data if needed)');a=s.index('        engineButton.setOnClickListener');b=s.index('        refresh.setOnClickListener',a);s=s[:a]+'''        engineButton.setOnClickListener(v->{
            if(busy)return;
            try{
                PrivateInputs.requireOffline(this);PrivateInputs.check(!PrivateInputs.receipt(this,true).exists()&&!WorkerEntry.receipt(this).exists(),"Engine already attempted; preserve result");
                PrivateInputs.check(PrivateInputs.root(this).isDirectory(),"Import original APK first");
                if(LocalData.ready(this)){startActivity(new Intent(this,WorkerEntry.class));return;}
                busy=true;status.setText("Preparing embedded base and DLC…");refresh();
                executor.execute(()->{
                    String line;
                    try{BundledData.prepare(this);line="PASS: bundled data ready. Tap Launch.";}
                    catch(Throwable e){line="FAIL embedded preparation: "+PrivateInputs.error(e);}
                    final String result=line;runOnUiThread(()->{busy=false;status.setText(result);refresh();});
                });
            }catch(Exception e){status.setText(PrivateInputs.error(e));}
        });
'''+s[b:];a=s.index('        dataButton.setEnabled');b=s.index('        sceneButton.setEnabled',a);s=s[:a]+'        engineButton.setEnabled(!busy&&staged&&!attempted);\n'+s[b:];a=s.index('        if((request==32||request==33)');b=s.index('        if(request!=PICK',a);s=s[:a]+s[b:];s=s.replace('resultLine="PASS: original APK and all four ARM64 libraries pinned, certificate matched. Ready.";','BundledData.prepare(this);\n                resultLine="PASS: original APK and libraries pinned; embedded base and DLC ready. Tap Launch.";');p.write_text(s)
for name in ('AndroidManifest.xml','WorkerEntry.java','build.sh'):
    p=out/name;s=p.read_text();
    for old,new in [('org.bravefrontier.cv70dlc','org.bravefrontier.cv71bundle'),('70001','71001'),('CV70.1','CV71.1'),('START: CV70 original','START: CV71 original'),('BF Offline CV70 DLC','BF Offline CV71 Bundle'),('CV70 Independent DLC','CV71 Independent Bundle'),('BF_CV70_Expanded_DLC_Test.apk','BF_CV71_Source_Only.apk')]:s=s.replace(old,new)
    p.write_text(s)
# Public CI creates source-only shell. The private packager adds ZIPs only locally.
edit('build.sh','"$bt/zipalign" -f 4 "$out/unsigned.apk" "$out/aligned.apk"','"$bt/zipalign" -f 4 "$out/unsigned.apk" "$out/aligned.apk"\ncp "$out/aligned.apk" "$out/delivery/CV71_source_only_aligned.apk"')
print('CV71: dual exact original profiles; one import, automatic private embedded staging; 4873 IDs unchanged')
