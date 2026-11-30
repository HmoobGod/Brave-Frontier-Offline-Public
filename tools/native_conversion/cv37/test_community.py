#!/usr/bin/env python3
"""Test generated worker block against real pinned MIT headers, with runtime fixtures."""
import pathlib,subprocess,sys,tempfile,hashlib
from prepare_community import generate
pins={'HttpClient.cpp':'8be9912b2ff81acd1a6996101dc97dd50cc2d227','HttpRequest.h':'0fde704cbc6415e8bf078218cd475bd812ad4448','HttpResponse.h':'d0321451fb9ab81f6c287a847177021fc44fceca'}
root=pathlib.Path(sys.argv[1]);here=pathlib.Path(__file__).resolve().parent
for f,pin in pins.items():
    b=(root/f).read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin,f
source=(root/'HttpClient.cpp').read_bytes();patched=generate(source)
try: generate(source+b'\n');raise AssertionError('changed upstream accepted')
except ValueError:pass
worker=patched.split('static void* networkThread(void *data)',1)[1].split('//Configure curl',1)[0]
assert all(x not in worker for x in ('processGetTask(','processPostTask(','processFileTask(','curl_easy_'))
assert 's_responseQueue->addObject(response)' in worker and 'resumeTarget(CCHttpClient::getInstance())' in worker
start=worker.index('        // CV36: only local bridge calls;');end=worker.index('        // add response packet into queue',start);block=worker[start:end]
with tempfile.TemporaryDirectory() as temp:
    d=pathlib.Path(temp)
    for f in ('HttpRequest.h','HttpResponse.h'):(d/f).write_bytes((root/f).read_bytes())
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
#include "trusted_download.hpp"
#include <iostream>
#include <fstream>
using namespace cocos2d::extension;
static int calls;
extern "C" int32_t bf_dispatch_v1(const bf_request_v1* req,bf_completion_v1 cb,void* ctx){
 ++calls;std::string target((const char*)req->target.data,req->target.size);assert(target=="/dls"||target=="/content/example.bin");
 const char bytes[]={'o',0,'k'};bf_response_v1 out{200,{bytes,3},nullptr,0};cb(ctx,&out);return BF_ACCEPTED;
}
static void run(CCHttpRequest* request,CCHttpResponse* response){
'''+block+'''}
int main(){
 CCHttpRequest req;req.setRequestType(CCHttpRequest::kHttpGet);req.setUrl("https://bf-offline.invalid/dls");CCHttpResponse res(&req);run(&req,&res);
 assert(res.isSucceed()&&res.getResponseCode()==200&&res.getResponseData()->size()==3&&res.getResponseData()->at(1)==0&&calls==1);
 req.setRequestType(CCHttpRequest::kHttpUnkown);req.setUrl("https://bf-offline.invalid/content/example.bin");CCHttpResponse absent(&req);run(&req,&absent);assert(!absent.isSucceed()&&calls==1);
 char dir[]="/tmp/bf-cv37-source-XXXXXX";assert(mkdtemp(dir));int fd=open(dir,O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);assert(fd>=0);
 std::string dest=std::string(dir)+"/example.bin";bf::cv37::Digest hash{};const unsigned char bytes[]={'o',0,'k'};SHA256(bytes,3,hash.data());
 bf::cv37::Entry entry{req.getUrl(),dest,"example.bin",3,hash};assert(bf::cv37::install_catalog(std::make_shared<bf::cv37::Catalog>(fd,std::vector<bf::cv37::Entry>{entry})));close(fd);
 req.setRequestData(dest.c_str(),dest.size()+1);CCHttpResponse file(&req);run(&req,&file);assert(file.isSucceed()&&file.getResponseCode()==200&&file.getResponseData()->empty()&&calls==2);
 std::ifstream input(dest,std::ios::binary);std::string actual((std::istreambuf_iterator<char>(input)),{});assert(actual==std::string("o\\0k",3));
 std::string bad=dest+".bad";req.setRequestData(bad.c_str(),bad.size()+1);CCHttpResponse rejected(&req);run(&req,&rejected);assert(!rejected.isSucceed()&&calls==2);
 req.setUrl("https://example.invalid/dls");req.setRequestType(CCHttpRequest::kHttpGet);CCHttpResponse outside(&req);run(&req,&outside);assert(!outside.isSucceed()&&calls==2);
 unlink(dest.c_str());rmdir(dir);std::cout<<"PASS: pinned typed Cocos source worker GET, trusted file completion and rejected destinations\\n";
}
''')
    subprocess.run(['clang','-std=c11','-D_GNU_SOURCE','-fsanitize=address,undefined','-c',str(here.parent/'cv21/file_delivery.c'),'-o',str(d/'publish.o')],check=True)
    subprocess.run(['clang++','-std=c++17','-pthread','-fsanitize=address,undefined','-I',str(here),str(d/'test.cpp'),str(d/'publish.o'),'-lcrypto','-o',str(d/'test')],check=True)
    subprocess.run([str(d/'test')],check=True)
print('PASS: exact upstream source gate, no active curl worker, response queue/scheduler preserved')
