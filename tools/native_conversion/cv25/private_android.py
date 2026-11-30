#!/usr/bin/env python3
"""Private disposable Android launch harness. Never downloads, modifies, or uploads APKs."""
import argparse, hashlib, json, os, pathlib, shutil, socket, subprocess, sys, time
from contextlib import suppress
P = pathlib.Path
APK_PIN = '59c1ee8ce4ec23029885e14071ff8c6896566537c20e01e97ff8422485fad27c'
PACKAGE = 'sg.gumi.bravefrontier'
ACTIVITY = PACKAGE + '/.BraveFrontier'

def sha(p):
    with open(p, 'rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()

def run(cmd, *, env=None, timeout=30, check=True, input=None):
    return subprocess.run([str(x) for x in cmd], env=env, timeout=timeout, check=check,
                          input=input, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, close_fds=True)

def guard(parent):
    ns = os.readlink('/proc/self/ns/net')
    if ns == parent: raise RuntimeError('not in separate network namespace')
    ip = shutil.which('ip')
    if not ip: raise RuntimeError('iproute2 required')
    links = json.loads(run([ip,'-j','link','show']).stdout)
    if [x['ifname'] for x in links] != ['lo']: raise RuntimeError('non-loopback interface')
    run([ip, 'link', 'set', 'lo', 'up'])
    routes = []
    for family in ('-4','-6'):
        rows=json.loads(run([ip,'-j',family,'route','show','table','all']).stdout)
        if any(x.get('dev')!='lo' or x.get('dst')=='default' for x in rows):
            raise RuntimeError('non-loopback route')
        routes += rows
    # A UDP connect performs a local route lookup, without sending a datagram.
    for family,addr in [(socket.AF_INET,('192.0.2.1',9)),(socket.AF_INET6,('2001:db8::1',9))]:
        with socket.socket(family,socket.SOCK_DGRAM) as s:
            try: s.connect(addr)
            except OSError: pass
            else: raise RuntimeError('external route lookup succeeded')
    # Confirm the only required communication, local ADB transport, is possible.
    with socket.socket() as server:
        server.bind(('127.0.0.1',0));server.listen(1);server.settimeout(2)
        with socket.create_connection(server.getsockname(),timeout=2) as client:
            with server.accept()[0] as conn:
                client.sendall(b'local');assert conn.recv(5)==b'local'
    return {'distinct_network_namespace':True,'interfaces':['lo'],'routes':routes,'external_ipv4_ipv6_route_lookup':'blocked','loopback_tcp':'pass'}

def paths(sdk, abi):
    items = {'emulator':sdk/'emulator/emulator','adb':sdk/'platform-tools/adb',
             'avdmanager':sdk/'cmdline-tools/latest/bin/avdmanager',
             'apksigner':sdk/'build-tools/35.0.0/apksigner'}
    image = sdk/'system-images/android-35/google_apis'/abi
    missing = [str(p) for p in items.values() if not p.is_file() or not os.access(p,os.X_OK)]
    missing += [str(image/n) for n in ('system.img','package.xml') if not (image/n).is_file()]
    if missing: raise RuntimeError('stage official SDK locally first: '+', '.join(missing))
    return items

def boot(a, env, out):
    tools=paths(a.sdk,a.abi)
    if sha(a.apk)!=APK_PIN: raise RuntimeError('original APK hash mismatch')
    run([tools['apksigner'],'verify',a.apk],env=env,timeout=60)
    sdk_id='system-images;android-35;google_apis;'+a.abi
    run([tools['avdmanager'],'create','avd','--name','cv25','--package',sdk_id],env=env,timeout=120,input='no\n')
    adb=tools['adb']; serial='emulator-5554'
    def device(*args,**kw): return run([adb,'-s',serial,*args],env=env,**kw)
    run([adb,'start-server'],env=env)
    if run([adb,'devices'],env=env).stdout.strip()!='List of devices attached':
        raise RuntimeError('unexpected ADB device')
    args=[tools['emulator'],'-avd','cv25','-port','5554','-no-window','-no-snapshot','-wipe-data',
          '-no-audio','-no-boot-anim','-camera-back','none','-camera-front','none','-gpu','swiftshader_indirect',
          '-accel',a.accel,'-memory','2048','-cores','2']
    proc=None
    try:
        with (out/'emulator.log').open('x') as f:
            proc=subprocess.Popen([str(x) for x in args],env=env,stdout=f,stderr=subprocess.STDOUT,close_fds=True,start_new_session=True)
        deadline=time.monotonic()+a.boot_timeout
        while time.monotonic()<deadline:
            if proc.poll() is not None: raise RuntimeError('emulator exited')
            try:
                if device('shell','getprop','sys.boot_completed',timeout=5,check=False).stdout.strip()=='1': break
            except subprocess.TimeoutExpired: pass
            time.sleep(2)
        else: raise RuntimeError('Android boot timeout')
        abis=device('shell','getprop','ro.product.cpu.abilist').stdout.strip()
        if 'arm64-v8a' not in abis.split(','): raise RuntimeError('ARM64 not admitted')
        (out/'abis.txt').write_text(abis+'\n')
        # No networked device, account or existing userdata. Do not grant additional permissions.
        device('install',a.apk,timeout=300)
        package=device('shell','dumpsys','package',PACKAGE).stdout
        if 'primaryCpuAbi=arm64-v8a' not in package: raise RuntimeError('unexpected installed ABI')
        (out/'package.txt').write_text(package)
        device('logcat','-c')
        started=device('shell','am','start','-W','-n',ACTIVITY,timeout=120,check=False)
        (out/'activity.txt').write_text(started.stdout)
        time.sleep(10)
        (out/'logcat.txt').write_text(device('logcat','-d',timeout=60,check=False).stdout)
        (out/'process.txt').write_text(device('shell','pidof',PACKAGE,check=False).stdout)
        (out/'activity_state.txt').write_text(device('shell','dumpsys','activity','activities',check=False).stdout)
        screenshot=subprocess.run([str(adb),'-s',serial,'exec-out','screencap','-p'],env=env,timeout=30,capture_output=True,close_fds=True)
        if screenshot.returncode==0 and screenshot.stdout.startswith(b'\x89PNG\r\n\x1a\n'):
            (out/'screen.png').write_bytes(screenshot.stdout)
        if sha(a.apk)!=APK_PIN: raise RuntimeError('original APK changed')
        (out/'STATUS.txt').write_text('Original app launch attempted; inspect actual Activity/log/process/screen evidence. No Home or gameplay claim.\n')
    finally:
        with suppress(Exception): device('emu','kill',timeout=5,check=False)
        with suppress(Exception): run([adb,'kill-server'],env=env,timeout=5,check=False)
        if proc and proc.poll() is None:
            import signal
            with suppress(ProcessLookupError): os.killpg(proc.pid,signal.SIGTERM)
            try: proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                with suppress(ProcessLookupError): os.killpg(proc.pid,signal.SIGKILL)
                proc.wait()

def main():
    p=argparse.ArgumentParser();p.add_argument('--self-test',action='store_true');p.add_argument('--sdk',type=P);p.add_argument('--apk',type=P);p.add_argument('--out',type=P,required=True);p.add_argument('--abi',choices=['x86_64','arm64-v8a'],default='x86_64');p.add_argument('--accel',choices=['off','on'],default='off');p.add_argument('--boot-timeout',type=int,default=1200);p.add_argument('--inside',help=argparse.SUPPRESS);a=p.parse_args()
    if not a.self_test and (not a.sdk or not a.apk):p.error('explicit private SDK and original APK required')
    if not a.inside:
        if a.out.exists():raise RuntimeError('output must be fresh')
        if not a.self_test:
            paths(a.sdk.resolve(strict=True),a.abi)
            if sha(a.apk)!=APK_PIN:raise RuntimeError('original APK hash mismatch')
        parent=os.readlink('/proc/self/ns/net')
        cmd=['unshare','--user','--map-root-user','--net','--',sys.executable,str(P(__file__).resolve()),*sys.argv[1:],'--inside',parent]
        raise SystemExit(subprocess.call(cmd,close_fds=True))
    report=guard(a.inside)
    os.umask(0o077);out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    (out/'isolation.json').write_text(json.dumps(report,indent=2)+'\n')
    if a.self_test: print(json.dumps(report));return
    a.sdk=a.sdk.resolve(strict=True);a.apk=a.apk.resolve(strict=True)
    home=out/'home';home.mkdir();avd=home/'avd';avd.mkdir()
    env={'HOME':str(home),'ANDROID_USER_HOME':str(home),'ANDROID_AVD_HOME':str(avd),
         'ANDROID_HOME':str(a.sdk),'ANDROID_SDK_ROOT':str(a.sdk),'ADB_SERVER_SOCKET':'tcp:127.0.0.1:5037',
         'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','ANDROID_I_WANT_MY_TCG':'yes'}
    boot(a,env,out)
if __name__=='__main__': main()
