#!/usr/bin/env python3
"""Generate a source-only offline Cocos worker patch for the pinned MIT file.
Never modify an APK, libgame.so, or a proprietary client binary.
The caller must configure the source client's endpoints to https://bf-offline.invalid.
"""
import hashlib
from pathlib import Path
import sys
PIN='8be9912b2ff81acd1a6996101dc97dd50cc2d227'

def blob(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

def generate(raw):
    if blob(raw)!=PIN: raise ValueError('unrecognized upstream HttpClient.cpp')
    s=raw.decode('utf-8')
    def replace(old,new):
        nonlocal s
        if s.count(old)!=1: raise ValueError('upstream anchor mismatch')
        s=s.replace(old,new)
    replace('#include "HttpClient.h"','#include "HttpClient.h"\n#include "offline_http.hpp"\n#include <exception>')
    start=s.index('        int responseCode = -1;')
    end=s.index('        // add response packet into queue',start)
    s=s[:start]+'''        // CV36: only local bridge calls; never execute curl or fallback to network.
        static bf::cv36::Transport localTransport(&bf_dispatch_v1);
        try {
            bf::cv36::complete_source_request(localTransport,*request,*response);
        } catch (const std::exception&) {
            response->setResponseCode(0);
            response->setSucceed(false);
            response->setErrorBuffer("Local transport processing failed");
        }

'''+s[end:]
    replace('        curl_global_init(CURL_GLOBAL_ALL); // __DECOMP__ BF custom data','        // CV36: no curl global initialization for offline worker.')
    # The dead curl helper definitions remain upstream source (not called by worker).
    # Keep the original queue, target retention, and main-thread callback unchanged.
    return s

def main():
    if len(sys.argv)!=3: raise SystemExit('usage: prepare_community.py PINNED_HttpClient.cpp OUTPUT.cpp')
    src,dst=map(Path,sys.argv[1:]);
    if dst.exists(): raise SystemExit('refusing to overwrite output')
    result=generate(src.read_bytes())
    with dst.open('x',encoding='utf-8') as f: f.write(result)
if __name__=='__main__': main()
