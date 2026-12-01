#pragma once
#include <string>
namespace cv52 {
inline bool guest_target(const std::string& key,std::string& target){
    target.clear();
    if(key.size()!=38||key.compare(0,6,"local-")!=0||key.find_first_not_of("0123456789abcdef",6)!=std::string::npos||key.find_first_not_of('0',6)==std::string::npos)return false;
    target="/accounts/guest/login/?device_id="+key;
    return true;
}
inline bool json_type(const std::string& header){
    const std::string type="application/json";
    return header==type||(header.size()>type.size()&&header.compare(0,type.size(),type)==0&&header[type.size()]==';');
}
}
