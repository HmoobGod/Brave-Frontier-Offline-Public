#include "guest_wire.hpp"
#include <cassert>
#include <iostream>
int main(){
    std::string valid="local-0123456789abcdef0123456789abcdef",target;
    assert(cv52::guest_target(valid,target));assert(target=="/accounts/guest/login/?device_id="+valid);
    unsigned n=2;
    for(const auto& bad:{std::string{},std::string("local-00000000000000000000000000000000"),valid+"&x=1",valid.substr(1),valid.substr(0,37),valid.substr(0,37)+"/",valid.substr(0,37)+"?",valid.substr(0,37)+"%",valid.substr(0,37)+"\n",valid.substr(0,37)+"A",valid.substr(0,37)+std::string(1,'\0'),std::string("https://remote.invalid")}){assert(!cv52::guest_target(bad,target));assert(target.empty());n+=2;}
    for(const auto& type:{"application/json","application/json; charset=utf-8"}){assert(cv52::json_type(type));n++;}
    for(const auto& type:{"","text/html","application/json-other","application/jsonp","application/jso"}){assert(!cv52::json_type(type));n++;}
    std::cout<<n<<" fixed local guest wire checks PASS\n";
}
