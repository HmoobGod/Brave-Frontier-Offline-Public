#include "inventory_qol.hpp"
#include <cassert>
#include <iostream>
#include <functional>
using namespace inventory_qol;
static int checks=0;
void check(bool condition){++checks; if(!condition) throw std::runtime_error("Failed check " + std::to_string(checks));}
void rejects(const std::function<void()>& f){++checks;try{f();}catch(const std::invalid_argument&){return;}throw std::runtime_error("Expected rejection " + std::to_string(checks));}
Unit unit(Id id, Id form=10, std::string type="swift", std::string label="Swift", unsigned level=1) {
    Unit u; u.owned_id=id;u.form_id=form;u.name="Test unit";u.type_key=std::move(type);u.type_label=std::move(label);u.level=level;u.protection_known=true;u.progressed=false;u.eligible_for_fusion=true;return u;
}
int main(){
    check(energy_counter_text(99999,true,true)=="\xe2\x88\x9e");
    check(energy_counter_text(99991,true,true)=="\xe2\x88\x9e");
    check(energy_counter_text(0,true,true)=="\xe2\x88\x9e");
    check(energy_counter_text(99999,true,false)=="Unlimited");
    check(energy_counter_text(99999,false,true)=="99999");
    check(energy_counter_text(0,false,true)=="0");
    Snapshot s{12,1,{unit(9),unit(2),unit(1),unit(3),unit(4),unit(5),unit(6),unit(7),unit(8),unit(10,10,"sturdy","Sturdy"),unit(11,11),unit(12)}};
    s.units[3].locked=true; s.units[4].favorite=true; s.units[5].assigned=true;
    s.units[6].equipped=true; s.units[7].progressed=true;s.units[7].level=70;
    s.units[8].protection_known=false;s.units[11].eligible_for_fusion=false;
    auto groups=stacks(s);check(groups.size()==3);
    check(stacks(s,"SWIFT").size()==2);check(stacks(s,"test").size()==3);check(stacks(s,"missing").empty());
    check(stacks(s,"",false).size()==s.units.size());
    const Key swift{10,"swift"};
    auto it=std::find_if(groups.begin(),groups.end(),[&](const Stack& a){return a.group==swift;});
    check(it!=groups.end());check(it->owned_ids.size()==10);check(it->type_label=="Swift");check(it->quantity_label()=="\xc3\x97" "10");check(it->eligible_bulk==2);
    auto copies=expand(s,swift);check(copies.size()==10);check(copies.back().owned_id==7);check(copies.back().level==70);
    auto p=start_plan(s);auto p1=add_quantity(s,p,swift,1,5);check(p.picks.empty());check(p1.picks[0].id==2);
    auto p2=add_quantity(s,p1,swift,1,5);check(p2.picks.size()==2);check(p2.picks[1].id==9);check(confirm_ids(s,p2,5)==std::vector<Id>({2,9}));
    rejects([&]{add_quantity(s,p2,swift,1,5);});rejects([&]{add_quantity(s,p,swift,3,5);});rejects([&]{add_quantity(s,p,swift,0,5);});rejects([&]{add_quantity(s,p,swift,2,1);});
    for (Id id:{1,3,4,5,6,8,12,100}) rejects([&]{add_explicit(s,p,id,5);});
    auto p3=add_explicit(s,p2,7,5);check(p3.picks.size()==3);check(p3.picks.back().explicitly_selected);
    rejects([&]{add_explicit(s,p3,7,5);});rejects([&]{add_explicit(s,p3,10,3);});
    auto p4=add_quantity(s,p3,{10,"sturdy"},1,5);check(p4.picks.back().id==10);
    auto p5=remove_pick(p4,2);rejects([&]{confirm_ids(s,p5,5);});check(confirm_ids(s,p5,5,true)==std::vector<Id>({9,7,10}));
    auto changed=s;++changed.revision;rejects([&]{confirm_ids(changed,p2,5);});
    changed=s;changed.units[0].locked=true;rejects([&]{confirm_ids(changed,p2,5);});
    changed=s;changed.units[1].progressed=true;rejects([&]{confirm_ids(changed,p2,5);});
    changed=s;changed.target=10;rejects([&]{confirm_ids(changed,p2,5);});
    changed=s;changed.units.erase(changed.units.begin());rejects([&]{confirm_ids(changed,p2,5);});
    changed=s;changed.units.push_back(changed.units[0]);rejects([&]{stacks(changed);});
    changed=s;changed.units[0].type_key.clear();rejects([&]{stacks(changed);});
    changed=s;changed.units[0].type_label="Other";rejects([&]{stacks(changed);});
    changed=s;changed.target=0;rejects([&]{start_plan(changed);});check(stacks(changed).size()==3);
    rejects([&]{confirm_ids(s,p,5);});rejects([&]{confirm_ids(s,p2,1);});
    Plan forged{s.revision,s.target,{{7,false}}};rejects([&]{confirm_ids(s,forged,5);});
    check(s.units.size()==12);check(s.units[7].level==70);
    Snapshot large{20,1,{unit(1)}};for(Id i=2;i<=5001;++i)large.units.push_back(unit(i));
    auto big=stacks(large);check(big.size()==1);check(big[0].owned_ids.size()==5001);check(big[0].eligible_bulk==5000);check(stacks(large,"",false).size()==5001);
    std::cout << checks << " checks PASS\n";
}
