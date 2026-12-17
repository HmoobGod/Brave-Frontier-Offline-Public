#pragma once

// Original, engine-independent presentation and selection model. No assets,
// proprietary engine hooks, save schema or game-specific identifiers.
#include <algorithm>
#include <cstddef>
#include <utility>
#include <cstdint>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

namespace inventory_qol {
using Id = std::uint64_t;
struct Unit {
    Id owned_id = 0;
    Id form_id = 0;                 // exact evolution/form, not character family
    std::string name;
    std::string type_key;          // stable, caller-supplied typing identifier
    std::string type_label;        // caller-localized display label
    unsigned level = 0;
    // Default-deny: adapters must establish all ownership/protection facts.
    bool protection_known = false;
    bool locked = false, favorite = false, assigned = false, equipped = false;
    bool progressed = true;        // includes invested skill/boost/enhancement resources
    bool eligible_for_fusion = false; // existing rules, evaluated for the chosen target
};
struct Key {
    Id form_id;
    std::string type_key;
    bool operator<(const Key& b) const {
        return std::tie(form_id,type_key) < std::tie(b.form_id,b.type_key);
    }
    bool operator==(const Key& b) const { return form_id==b.form_id && type_key==b.type_key; }
};
inline Key key(const Unit& u) { return {u.form_id,u.type_key}; }
struct Stack {
    Key group;
    std::string name, type_label;
    std::vector<Id> owned_ids;
    std::size_t eligible_bulk = 0;
    std::string quantity_label() const { return "\xc3\x97" + std::to_string(owned_ids.size()); }
};
inline std::string energy_counter_text(std::int64_t energy, bool unlimited_policy_active,
                                       bool infinity_glyph_available) {
    if (!unlimited_policy_active) return std::to_string(energy);
    return infinity_glyph_available ? "\xe2\x88\x9e" : "Unlimited";
}
inline bool manual_eligible(const Unit& u, Id target) {
    return target != 0 && u.owned_id != target && u.protection_known &&
        !u.locked && !u.favorite && !u.assigned && !u.equipped && u.eligible_for_fusion;
}
inline bool bulk_eligible(const Unit& u, Id target) {
    return manual_eligible(u,target) && !u.progressed;
}
inline std::string ascii_fold(std::string s) {
    for (char& c : s) if (c >= 'A' && c <= 'Z') c = char(c - 'A' + 'a');
    return s;
}
struct Snapshot {
    std::uint64_t revision;
    // The owner's authoritative state must advance this revision for ANY change
    // to ownership, protection, fusion rules, target-dependent eligibility, etc.
    Id target;
    std::vector<Unit> units;
};
inline std::map<Id,const Unit*> index(const Snapshot& snapshot) {
    std::map<Id,const Unit*> result;
    std::map<Key,std::pair<std::string,std::string>> labels;
    for (const auto& u : snapshot.units) {
        if (!u.owned_id || !u.form_id || u.type_key.empty() || u.type_label.empty() || u.name.empty())
            throw std::invalid_argument("Incomplete unit identity or label");
        if (!result.emplace(u.owned_id,&u).second) throw std::invalid_argument("Duplicate owned ID");
        auto l=labels.emplace(key(u),std::make_pair(u.name,u.type_label));
        if (!l.second && l.first->second!=std::make_pair(u.name,u.type_label))
            throw std::invalid_argument("Inconsistent group labels");
    }
    if (snapshot.target && !result.count(snapshot.target)) throw std::invalid_argument("Unknown target");
    return result;
}
inline std::vector<Stack> stacks(const Snapshot& snapshot, const std::string& query="", bool grouped=true) {
    index(snapshot); // validate the entire ownership snapshot before presenting it
    std::map<Key,Stack> by_key;
    std::vector<Stack> output;
    const auto q=ascii_fold(query);
    for (const auto& u : snapshot.units) {
        if (!q.empty() && ascii_fold(u.name).find(q)==std::string::npos &&
            ascii_fold(u.type_label).find(q)==std::string::npos) continue;
        const auto k=key(u);
        if (!grouped) {
            output.push_back({k,u.name,u.type_label,{u.owned_id},bulk_eligible(u,snapshot.target)?1u:0u});
            continue;
        }
        auto& s=by_key.try_emplace(k,Stack{k,u.name,u.type_label,{},0}).first->second;
        s.owned_ids.push_back(u.owned_id);
        if (bulk_eligible(u,snapshot.target)) ++s.eligible_bulk;
    }
    for (auto& item:by_key) output.push_back(std::move(item.second));
    for (auto& s:output) std::sort(s.owned_ids.begin(),s.owned_ids.end());
    std::sort(output.begin(),output.end(),[](const Stack& a,const Stack& b){
        return std::tie(a.name,a.group,a.owned_ids.front()) < std::tie(b.name,b.group,b.owned_ids.front());
    });
    return output;
}
// Expand a card against current data; copies are never collapsed in persistent storage.
inline std::vector<Unit> expand(const Snapshot& snapshot, const Key& group) {
    index(snapshot);
    std::vector<Unit> result;
    for (const auto& u:snapshot.units) if(key(u)==group) result.push_back(u);
    std::sort(result.begin(),result.end(),[](const Unit& a,const Unit& b){return std::tie(a.level,a.owned_id)<std::tie(b.level,b.owned_id);});
    return result;
}
struct Pick { Id id; bool explicitly_selected; };
struct Plan {
    std::uint64_t revision;
    Id target;
    std::vector<Pick> picks;
};
inline void validate(const Snapshot& fresh,const Plan& plan,std::size_t limit) {
    auto owned=index(fresh);
    if (plan.revision!=fresh.revision || !plan.target || plan.target!=fresh.target)
        throw std::invalid_argument("Stale selection or target; refresh the inventory");
    if (plan.picks.size()>limit) throw std::invalid_argument("Material limit exceeded");
    std::set<Id> seen;
    for (const auto& pick:plan.picks) {
        auto it=owned.find(pick.id);
        if (it==owned.end() || !seen.insert(pick.id).second) throw std::invalid_argument("Unknown or duplicate material");
        if (pick.explicitly_selected ? !manual_eligible(*it->second,plan.target) : !bulk_eligible(*it->second,plan.target))
            throw std::invalid_argument("Material is protected or no longer eligible");
    }
}
inline Plan start_plan(const Snapshot& snapshot) {
    index(snapshot);
    if(!snapshot.target) throw std::invalid_argument("Choose a fusion target first");
    return {snapshot.revision,snapshot.target,{}};
}
inline Plan add_quantity(const Snapshot& snapshot, const Plan& current, const Key& group,
                         std::size_t quantity, std::size_t limit) {
    validate(snapshot,current,limit);
    if (!quantity || quantity>limit-current.picks.size()) throw std::invalid_argument("Invalid quantity");
    std::set<Id> selected;
    for (const auto& p:current.picks) selected.insert(p.id);
    std::vector<Unit> candidates;
    for (const auto& u:expand(snapshot,group)) if (bulk_eligible(u,snapshot.target) && !selected.count(u.owned_id)) candidates.push_back(u);
    if (quantity>candidates.size()) throw std::invalid_argument("Not enough safe copies");
    Plan next=current;
    for(std::size_t i=0;i<quantity;++i) next.picks.push_back({candidates[i].owned_id,false});
    validate(snapshot,next,limit);
    return next;
}
inline Plan add_explicit(const Snapshot& snapshot,const Plan& current,Id id,std::size_t limit) {
    validate(snapshot,current,limit);
    Plan next=current;
    next.picks.push_back({id,true});
    validate(snapshot,next,limit);
    return next;
}
inline Plan remove_pick(Plan current,Id id) {
    current.picks.erase(std::remove_if(current.picks.begin(),current.picks.end(),[id](const Pick& p){return p.id==id;}),current.picks.end());
    return current;
}
// Submit these exact IDs only after explicit user confirmation and validate()
// inside the application's existing authoritative transaction. This component
// does not execute fusion, charge costs, grant rewards, or write to saves.
inline std::vector<Id> confirm_ids(const Snapshot& fresh,const Plan& plan,std::size_t limit, bool invested_approved=false) {
    validate(fresh,plan,limit);
    if(plan.picks.empty()) throw std::invalid_argument("Select at least one material");
    std::vector<Id> out;
    const auto owned=index(fresh);
    for (const auto& p:plan.picks) {
        if (owned.at(p.id)->progressed && !invested_approved)
            throw std::invalid_argument("Explicit investment confirmation required");
        out.push_back(p.id);
    }
    return out;
}
} // namespace inventory_qol
