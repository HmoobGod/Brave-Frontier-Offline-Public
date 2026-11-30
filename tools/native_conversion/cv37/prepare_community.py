#!/usr/bin/env python3
"""Extend pinned CV36 source transformation with opt-in trusted file delivery."""
from pathlib import Path
import sys, importlib.util
spec=importlib.util.spec_from_file_location("cv36_prepare",Path(__file__).resolve().parent.parent/"cv36"/"prepare_community.py")
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
cv36_generate=module.generate

def generate(raw):
    s=cv36_generate(raw)
    old='#include "offline_http.hpp"'
    assert s.count(old)==1
    s=s.replace(old,'#include "trusted_download.hpp"')
    old='bf::cv36::complete_source_request(localTransport,*request,*response);'
    assert s.count(old)==1
    return s.replace(old,'bf::cv37::complete_source_request(localTransport,*request,*response);')

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('usage: prepare_community.py PINNED_HttpClient.cpp OUTPUT.cpp')
    src,dst=map(Path,sys.argv[1:])
    result=generate(src.read_bytes())
    with dst.open('x',encoding='utf-8') as f:f.write(result)
