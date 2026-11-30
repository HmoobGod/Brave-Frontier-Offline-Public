#pragma once
#include "../cv19/worker_transport.hpp"
#include <algorithm>
#include <cctype>
#include <stdexcept>
#include <string_view>

// Source-level worker adapter. Never interprets private binary object layouts.
// The calling source client must configure its service endpoints to the local origin.
namespace bf::cv36 {
struct Request {
    std::string method, url, body;
    std::vector<std::string> headers;
};
struct Result {
    bool success=false;
    int status=0;
    std::vector<char> body;
    std::vector<std::pair<std::string,std::string>> headers;
    std::string error;
};
inline bool token(char c) {
    return (c>='A'&&c<='Z')||(c>='a'&&c<='z')||(c>='0'&&c<='9')||std::string_view("!#$%&'*+-.^_`|~").find(c)!=std::string_view::npos;
}
inline bool printable(std::string_view s) {
    return std::all_of(s.begin(),s.end(),[](unsigned char c){return c>=32&&c<127;});
}
inline std::string lower(std::string s) {
    for(char& c:s)if(c>='A'&&c<='Z')c=static_cast<char>(c-'A'+'a');
    return s;
}
inline std::string target_for(std::string_view url) {
    constexpr std::string_view origin="https://bf-offline.invalid";
    if(url.size()>8192+origin.size()||url.substr(0,origin.size())!=origin)throw std::invalid_argument("nonlocal origin");
    auto t=url.substr(origin.size());
    if(t.empty()||t.front()!='/'||t.substr(0,2)=="//"||!printable(t)||t.find_first_of("#\\ ")!=std::string_view::npos)throw std::invalid_argument("invalid local target");
    // Keep original escaping and query byte order; reject path traversal and ambiguous delimiters.
    auto path=t.substr(0,t.find('?'));
    for(size_t i=0;i<t.size();++i)if(t[i]=='%'){
        auto hex=[](char x){return (x>='0'&&x<='9')||(x>='A'&&x<='F')||(x>='a'&&x<='f');};
        if(i+2>=t.size()||!hex(t[i+1])||!hex(t[i+2]))throw std::invalid_argument("malformed escaping");
        i+=2;
    }
    auto folded=lower(std::string(path));
    if(folded.find('%')!=std::string::npos||folded.find("//")!=std::string::npos)throw std::invalid_argument("ambiguous path");
    for(size_t start=1;start<=path.size();){auto end=path.find('/',start);auto part=path.substr(start,end==path.npos?path.size()-start:end-start);if(part=="."||part=="..")throw std::invalid_argument("traversal");if(end==path.npos)break;start=end+1;}
    return std::string(t);
}
class Transport {
    bf::cv19::WorkerTransport worker_;
    static bf_slice slice(const std::string& s){return {s.data(),s.size()};}
public:
    explicit Transport(bf::cv19::Dispatch dispatch):worker_(dispatch){}
    Result request(const Request& in,std::chrono::milliseconds timeout=std::chrono::seconds(90)) {
        Result result;
        try {
            if((in.method!="GET"&&in.method!="POST")||(in.method=="GET"&&!in.body.empty())||in.body.size()>8u*1024u*1024u||in.headers.size()>128)throw std::invalid_argument("unsupported request");
            auto target=target_for(in.url);
            std::vector<std::pair<std::string,std::string>> parsed;
            for(const auto& line:in.headers){
                auto pos=line.find(':');
                if(pos==0||pos==std::string::npos||pos>128||line.size()>16513)throw std::invalid_argument("invalid header");
                std::string name=line.substr(0,pos),value=line.substr(pos+1);
                if(!std::all_of(name.begin(),name.end(),token)||!printable(value))throw std::invalid_argument("invalid header");
                auto first=value.find_first_not_of(' ');
                if(first==std::string::npos)value.clear();else value.erase(0,first);
                if(value.size()>16384)throw std::invalid_argument("header too long");
                auto key=lower(name);
                // Do not propagate socket/framing/proxy/host controls or range writes.
                if(key=="host"||key=="content-length"||key=="connection"||key=="transfer-encoding"||key=="accept-encoding"||key=="expect")continue;
                if(key=="range"||key=="proxy-authorization"||key=="proxy-connection"||key=="upgrade"||key=="te"||key=="trailer")throw std::invalid_argument("unsupported header");
                parsed.emplace_back(std::move(name),std::move(value));
            }
            std::vector<bf_header> headers;headers.reserve(parsed.size());
            for(auto& h:parsed)headers.push_back({slice(h.first),slice(h.second)});
            bf_request_v1 req{slice(in.method),slice(target),slice(in.body),headers.data(),headers.size()};
            auto reply=worker_.request(req,timeout);
            if(reply.outcome!=bf::cv19::Outcome::reply){result.error="Local bridge rejected, busy, invalid or uncertain; no network fallback";return result;}
            result.status=reply.http_status;
            result.body.assign(reply.body.begin(),reply.body.end());
            result.headers=std::move(reply.headers);
            result.success=result.status==200;
            if(!result.success)result.error="Local HTTP status "+std::to_string(result.status);
            return result;
        }catch(const std::exception&){result.error="Local request invalid; no network fallback";return result;}
    }
};
// Intended for the licensed Cocos source worker only, using typed public accessors.
// Existing Cocos response queue/scheduler remains responsible for callbacks.
template<class RequestType,class ResponseType>
void complete_source_request(Transport& transport,RequestType& request,ResponseType& response) {
    Request data;
    auto method=request.getRequestType();
    if(method==RequestType::kHttpGet)data.method="GET";
    else if(method==RequestType::kHttpPost)data.method="POST";
    else {response.setResponseCode(0);response.setSucceed(false);response.setErrorBuffer("Local file requests need a trusted file destination");return;}
    const char* url=request.getUrl();if(url)data.url=url;
    data.headers=request.getHeaders();
    if(data.method=="POST"){
        int n=request.getRequestDataSize();
        if(n<0||n>8*1024*1024||(n>0&&!request.getRequestData())){response.setResponseCode(0);response.setSucceed(false);response.setErrorBuffer("Invalid local body");return;}
        if(n)data.body.assign(request.getRequestData(),static_cast<size_t>(n));
    }
    Result r=transport.request(data);
    response.setResponseCode(r.status);
    response.setResponseData(&r.body);
    response.setSucceed(r.success);
    response.setErrorBuffer(r.error.c_str());
    // The pinned community CCHttpResponse lacks a header setter. Do not pretend
    // cookie/session headers are consumed by that client; expose them at Result level.
}
}
