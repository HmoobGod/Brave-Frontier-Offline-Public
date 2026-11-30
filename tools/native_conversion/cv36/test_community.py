#!/usr/bin/env python3
"""Exercise exact generated worker block with real pinned MIT request/response headers.
Cocos runtime objects are minimal compile fixtures, not an original client binary.
"""
import pathlib, subprocess, sys, tempfile
from prepare_community import blob,generate
pins={'HttpClient.cpp':'8be9912b2ff81acd1a6996101dc97dd50cc2d227','HttpRequest.h':'0fde704cbc6415e8bf078218cd475bd812ad4448','HttpResponse.h':'d0321451fb9ab81f6c287a847177021fc44fceca'}
root=pathlib.Path(sys.argv[1])
for f,pin in pins.items(): assert blob((root/f).read_bytes())==pin,f
source=(root/'HttpClient.cpp').read_bytes();patched=generate(source)
try: generate(source+b'\n');raise AssertionError('modified upstream accepted')
except ValueError:pass
worker=patched.split('static void* networkThread(void *data)',1)[1].split('//Configure curl',1)[0]
assert 'processGetTask(' not in worker and 'processPostTask(' not in worker and 'processFileTask(' not in worker and 'curl_easy_' not in worker
assert 's_responseQueue->addObject(response)' in worker and 'resumeTarget(CCHttpClient::getInstance())' in worker
assert 'curl_global_init(CURL_GLOBAL_ALL)' not in patched
start=worker.index('        // CV36: only local bridge calls;');end=worker.index('        // add response packet into queue',start)
block=worker[start:end]
with tempfile.TemporaryDirectory() as temp:
    d=pathlib.Path(temp)
    for name in ['HttpRequest.h','HttpResponse.h']:(d/name).write_bytes((root/name).read_bytes())
    (d/'cocos2d.h').write_text('''#pragma once
#include <string>
#include <vector>
#include <ctime>
#include <cassert>
#define CCAssert(x,y) assert(x)
namespace cocos2d {
class CCNode {};
class CCObject { public: virtual ~CCObject()=default; void retain(){} void release(){} };
using SEL_CallFuncND=void(CCObject::*)(CCNode*,void*);
}
''')
    (d/'ExtensionMacros.h').write_text('#pragma once\n#define NS_CC_EXT_BEGIN namespace cocos2d { namespace extension {\n#define NS_CC_EXT_END }}\n')
    (d/'test.cpp').write_text('''#include "HttpResponse.h"
#include "offline_http.hpp"
#include <iostream>
using namespace cocos2d::extension;
static int calls;
extern "C" int32_t bf_dispatch_v1(const bf_request_v1* req,bf_completion_v1 cb,void* ctx){
 ++calls;assert(std::string((const char*)req->target.data,req->target.size)=="/dls");
 const char bytes[]={'o',0,'k'};bf_response_v1 out{200,{bytes,3},nullptr,0};cb(ctx,&out);return BF_ACCEPTED;
}
static void run(CCHttpRequest* request,CCHttpResponse* response){
'''+block+'''}
int main(){
 CCHttpRequest req;req.setRequestType(CCHttpRequest::kHttpGet);req.setUrl("https://bf-offline.invalid/dls");CCHttpResponse res(&req);run(&req,&res);
 assert(res.isSucceed()&&res.getResponseCode()==200&&res.getResponseData()->size()==3&&res.getResponseData()->at(1)==0&&calls==1);
 req.setUrl("https://example.invalid/dls");CCHttpResponse rejected(&req);run(&req,&rejected);assert(!rejected.isSucceed()&&calls==1);
 req.setRequestType(CCHttpRequest::kHttpUnkown);CCHttpResponse file(&req);run(&req,&file);assert(!file.isSucceed()&&calls==1);
 std::cout<<"PASS: generated worker block compiled with actual pinned MIT headers; local DLS, external and file rejection\\n";
}
''')
    subprocess.run(['clang++','-std=c++17','-pthread','-fsanitize=address,undefined','-I',str(pathlib.Path(__file__).resolve().parent),str(d/'test.cpp'),'-o',str(d/'test')],check=True)
    subprocess.run([str(d/'test')],check=True)
print('PASS: upstream hash gate, source-only transformation, preserved queue/scheduler, no active curl worker')
