package org.bravefrontier.cv29activity;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Pure Java engine for CV118 Brave Frontier Box QoL (untouched duplicate stacking,
 * simple unit-name search, unlimited-material duplicate fusion, and auto EXP/Imp/BB enhancement).
 * Kept free of Android framework dependencies so it runs directly in host JDK unit tests.
 */
public final class BoxQolEngine {
    public static final int MAX_LEVEL_CAP = 150;
    public static final int MAX_BB_LEVEL = 10;
    public static final int DUP_EXP_PER_COPY = 1000;
    public static final int DUP_ZEL_PER_COPY = 100;
    public static final int ENH_ZEL_PER_MATERIAL = 100;

    public static final class UnitRow {
        public long userUnitId;
        public int unitId;
        public int unitTypeId;
        public int unitLvl;
        public int exp;
        public int totalExp;
        public int baseHp, baseAtk, baseDef, baseRec;
        public int extHp, extAtk, extDef, extRec;
        public int bbLvl, sbbLvl;
        public int favoriteFlg;
        public int eqipItemId, eqipItemId2;
        public int sphereExt;
        public int feSp;
        public int omniLevel;
        public String element;
        public boolean inDeck;
        public String name;

        public String typeName() {
            switch (unitTypeId) {
                case 1: return "Lord";
                case 2: return "Anima";
                case 3: return "Breaker";
                case 4: return "Guardian";
                case 5: return "Oracle";
                case 6: return "Rex";
                default: return "Type " + unitTypeId;
            }
        }

        public boolean isProtected() {
            return favoriteFlg != 0 || eqipItemId != 0 || eqipItemId2 != 0 || inDeck;
        }

        public boolean isInvested() {
            return unitLvl > 1 || exp > 1 || extHp > 0 || extAtk > 0 || extDef > 0 || extRec > 0
                    || bbLvl > 1 || sbbLvl > 0 || sphereExt != 0 || omniLevel > 0;
        }

        public boolean isUntouched() {
            return !isProtected() && !isInvested();
        }

        public String displayName() {
            if (name != null && !name.isEmpty()) return name;
            return knownUnitName(unitId);
        }

        public String protectionReason() {
            List<String> r = new ArrayList<String>();
            if (inDeck) r.add("Squad");
            if (favoriteFlg != 0) r.add("Favorite");
            if (eqipItemId != 0 || eqipItemId2 != 0) r.add("Equipped");
            if (isInvested()) r.add("Invested");
            if (r.isEmpty()) return "";
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < r.size(); i++) {
                if (i > 0) sb.append(" · ");
                sb.append(r.get(i));
            }
            return sb.toString();
        }
    }

    public static final class StackCard {
        public final String key;
        public final List<UnitRow> units = new ArrayList<UnitRow>();
        public StackCard(String key) { this.key = key; }
        public UnitRow lead() { return units.get(0); }
    }

    public static final class FusionPlan {
        public long targetId;
        public List<Long> materialIds = new ArrayList<Long>();
        public int quantity;
        public int maxQuantity;
        public int zelCost;
        public int gainedExp;
        public int beforeLvl, afterLvl;
        public int beforeExp, afterExp;
        public int beforeTotalExp, afterTotalExp;
        public int beforeBb, afterBb;
        public int beforeSbb, afterSbb;
        public int beforeHp, afterHp;
        public int beforeAtk, afterAtk;
        public int beforeDef, afterDef;
        public int beforeRec, afterRec;
    }

    public static final class EnhancePlan {
        public long targetId;
        public String mode;
        public List<Long> materialIds = new ArrayList<Long>();
        public int expUsed, impUsed, bbUsed;
        public int zelCost;
        public int beforeLvl, afterLvl;
        public int beforeExp, afterExp;
        public int beforeTotalExp, afterTotalExp;
        public int beforeExtHp, afterExtHp;
        public int beforeExtAtk, afterExtAtk;
        public int beforeExtDef, afterExtDef;
        public int beforeExtRec, afterExtRec;
        public int beforeBb, afterBb;
        public int beforeSbb, afterSbb;
        public int beforeSp, afterSp;
        public int beforeHp, afterHp;
        public int beforeAtk, afterAtk;
        public int beforeDef, afterDef;
        public int beforeRec, afterRec;
    }

    public static final class ImpGain {
        public final int hp, atk, def, rec;
        public ImpGain(int hp, int atk, int def, int rec) {
            this.hp = hp; this.atk = atk; this.def = def; this.rec = rec;
        }
    }

    private static final Map<Integer, String> KNOWN_NAMES = new HashMap<Integer, String>();
    private static final Map<Integer, ImpGain> IMP_BONUSES = new HashMap<Integer, ImpGain>();
    private static final Map<Integer, Integer> FROG_BB_BOOST = new HashMap<Integer, Integer>();
    private static final Map<Integer, Integer> METAL_EXP_GAIN = new HashMap<Integer, Integer>();

    static {
        // Imps (exact IDs from UnitMix.cpp)
        IMP_BONUSES.put(40432, new ImpGain(50, 0, 0, 0));
        IMP_BONUSES.put(10452, new ImpGain(0, 20, 0, 0));
        IMP_BONUSES.put(20442, new ImpGain(0, 0, 20, 0));
        IMP_BONUSES.put(30432, new ImpGain(0, 0, 0, 20));
        IMP_BONUSES.put(50612, new ImpGain(150, 60, 60, 60));

        KNOWN_NAMES.put(40432, "Vigor Imp Molin");
        KNOWN_NAMES.put(10452, "Power Imp Pakpak");
        KNOWN_NAMES.put(20442, "Guard Imp Ganju");
        KNOWN_NAMES.put(30432, "Healing Imp Fwahl");
        KNOWN_NAMES.put(50612, "Almighty Imp Arton");

        // Burst / Omni / Sphere Frogs
        FROG_BB_BOOST.put(20301, 1);
        FROG_BB_BOOST.put(20303, 5);
        FROG_BB_BOOST.put(750004, 20);
        FROG_BB_BOOST.put(750003, 1);

        KNOWN_NAMES.put(20301, "Burst Frog");
        KNOWN_NAMES.put(20302, "Sphere Frog");
        KNOWN_NAMES.put(20303, "Burst Emperor");
        KNOWN_NAMES.put(750003, "Omni Frog");
        KNOWN_NAMES.put(750004, "Burst Queen");
        KNOWN_NAMES.put(750005, "Omni Emperor");

        // Standard Metal Ghost / King / God / Crystal EXP fodder across elements
        int[] metalBases = { 20000, 10080, 20080, 30080, 40080, 50080, 60080 };
        String[] metalElems = { "Metal", "Fire", "Water", "Earth", "Thunder", "Light", "Dark" };
        String[] metalTiers = { "Ghost", "King", "God", "Crystal" };
        int[] metalExp = { 1500, 15000, 50000, 150000 };
        for (int e = 0; e < metalBases.length; e++) {
            for (int t = 0; t < 4; t++) {
                int id = metalBases[e] + (t + 1);
                METAL_EXP_GAIN.put(id, metalExp[t]);
                KNOWN_NAMES.put(id, metalElems[e] + " " + metalTiers[t]);
            }
        }

        // Six Heroes & iconic starters (fallback if local dictionary is absent)
        String[] heroLines = { "Vargas", "Selena", "Lance", "Eze", "Atro", "Magress" };
        int[] heroBase = { 10010, 20010, 30010, 40010, 50010, 60010 };
        for (int h = 0; h < heroLines.length; h++) {
            for (int star = 1; star <= 8; star++) {
                KNOWN_NAMES.put(heroBase[h] + star, heroLines[h] + " (" + star + "★)");
            }
        }
    }

    public static String knownUnitName(int unitId) {
        String n = KNOWN_NAMES.get(unitId);
        return n != null ? n : ("Unit #" + unitId);
    }

    public static ImpGain impBonus(int unitId) { return IMP_BONUSES.get(unitId); }
    public static int frogBbBoost(int unitId) {
        Integer v = FROG_BB_BOOST.get(unitId);
        return v != null ? v : 0;
    }
    public static int metalExpGain(int unitId) {
        Integer v = METAL_EXP_GAIN.get(unitId);
        return v != null ? v : 0;
    }

    public static int expForLevel(int level) {
        int lv = Math.max(1, Math.min(MAX_LEVEL_CAP, level));
        return (lv - 1) * 1000;
    }

    public static int levelForExp(int currentLvl, int newTotalExp) {
        int computed = 1 + Math.max(0, newTotalExp) / 1000;
        return Math.max(currentLvl, Math.min(MAX_LEVEL_CAP, computed));
    }

    private static int scaleBaseStat(int currentStat, int oldLvl, int newLvl) {
        if (newLvl <= oldLvl || currentStat <= 0) return currentStat;
        int gain = Math.max(newLvl - oldLvl, (int) Math.round(currentStat * (newLvl - oldLvl) * 0.015));
        return currentStat + gain;
    }

    public static List<StackCard> buildCards(List<UnitRow> units, String query, String sort) {
        String q = query == null ? "" : query.trim().toLowerCase(Locale.ROOT);
        Map<String, StackCard> map = new LinkedHashMap<String, StackCard>();
        for (UnitRow u : units) {
            if (!q.isEmpty()) {
                String nm = u.displayName().toLowerCase(Locale.ROOT);
                if (!nm.contains(q) && !String.valueOf(u.unitId).contains(q)) continue;
            }
            String key = u.isUntouched() ? (u.unitId + ":" + u.unitTypeId) : ("id:" + u.userUnitId);
            StackCard card = map.get(key);
            if (card == null) {
                card = new StackCard(key);
                map.put(key, card);
            }
            card.units.add(u);
        }
        List<StackCard> cards = new ArrayList<StackCard>(map.values());
        for (StackCard c : cards) {
            Collections.sort(c.units, new Comparator<UnitRow>() {
                @Override public int compare(UnitRow a, UnitRow b) {
                    return Long.compare(a.userUnitId, b.userUnitId);
                }
            });
        }
        final String mode = sort == null ? "level" : sort;
        Collections.sort(cards, new Comparator<StackCard>() {
            @Override public int compare(StackCard a, StackCard b) {
                UnitRow ua = a.lead(), ub = b.lead();
                int cmp = 0;
                if ("quantity".equals(mode)) {
                    cmp = Integer.compare(b.units.size(), a.units.size());
                } else if ("name".equals(mode)) {
                    cmp = ua.displayName().compareToIgnoreCase(ub.displayName());
                } else if ("recent".equals(mode)) {
                    long maxA = a.units.get(a.units.size() - 1).userUnitId;
                    long maxB = b.units.get(b.units.size() - 1).userUnitId;
                    cmp = Long.compare(maxB, maxA);
                } else if ("unit_id".equals(mode)) {
                    cmp = Integer.compare(ua.unitId, ub.unitId);
                } else {
                    cmp = Integer.compare(ub.unitLvl, ua.unitLvl);
                }
                if (cmp != 0) return cmp;
                cmp = ua.displayName().compareToIgnoreCase(ub.displayName());
                if (cmp != 0) return cmp;
                cmp = Integer.compare(ua.unitTypeId, ub.unitTypeId);
                if (cmp != 0) return cmp;
                return Long.compare(ua.userUnitId, ub.userUnitId);
            }
        });
        return cards;
    }

    public static List<UnitRow> eligibleDuplicates(List<UnitRow> units, UnitRow target) {
        List<UnitRow> out = new ArrayList<UnitRow>();
        for (UnitRow u : units) {
            if (u.userUnitId == target.userUnitId) continue;
            if (u.unitId != target.unitId) continue;
            if (!u.isUntouched()) continue;
            out.add(u);
        }
        Collections.sort(out, new Comparator<UnitRow>() {
            @Override public int compare(UnitRow a, UnitRow b) {
                int c = Integer.compare(a.unitLvl, b.unitLvl);
                return c != 0 ? c : Long.compare(a.userUnitId, b.userUnitId);
            }
        });
        return out;
    }

    public static FusionPlan previewDuplicateFusion(List<UnitRow> units, long targetId, int quantity, long zel) {
        UnitRow target = findById(units, targetId);
        if (target == null) throw new IllegalArgumentException("Target unit not found");
        List<UnitRow> elig = eligibleDuplicates(units, target);
        int maxByZel = (int) Math.min(Integer.MAX_VALUE, Math.max(0L, zel) / DUP_ZEL_PER_COPY);
        int maxQty = Math.min(elig.size(), maxByZel);
        if (maxQty <= 0) throw new IllegalArgumentException("No eligible untouched duplicates or insufficient Zel");
        if (quantity <= 0 || quantity > maxQty) {
            throw new IllegalArgumentException("Quantity must be between 1 and " + maxQty);
        }

        FusionPlan p = new FusionPlan();
        p.targetId = targetId;
        p.quantity = quantity;
        p.maxQuantity = maxQty;
        p.zelCost = quantity * DUP_ZEL_PER_COPY;
        p.gainedExp = quantity * DUP_EXP_PER_COPY;
        for (int i = 0; i < quantity; i++) p.materialIds.add(elig.get(i).userUnitId);

        p.beforeLvl = Math.max(1, target.unitLvl);
        p.beforeExp = Math.max(0, target.exp);
        p.beforeTotalExp = Math.max(0, target.totalExp);
        p.afterExp = p.beforeExp + p.gainedExp;
        p.afterTotalExp = p.beforeTotalExp + p.gainedExp;
        p.afterLvl = levelForExp(p.beforeLvl, p.afterTotalExp);

        p.beforeHp = target.baseHp; p.afterHp = scaleBaseStat(target.baseHp, p.beforeLvl, p.afterLvl);
        p.beforeAtk = target.baseAtk; p.afterAtk = scaleBaseStat(target.baseAtk, p.beforeLvl, p.afterLvl);
        p.beforeDef = target.baseDef; p.afterDef = scaleBaseStat(target.baseDef, p.beforeLvl, p.afterLvl);
        p.beforeRec = target.baseRec; p.afterRec = scaleBaseStat(target.baseRec, p.beforeLvl, p.afterLvl);

        p.beforeBb = Math.max(1, target.bbLvl);
        p.beforeSbb = Math.max(0, target.sbbLvl);
        int remBb = quantity;
        int bbGain = Math.min(Math.max(0, MAX_BB_LEVEL - p.beforeBb), remBb);
        p.afterBb = p.beforeBb + bbGain;
        remBb -= bbGain;
        if (p.beforeSbb > 0 && remBb > 0) {
            p.afterSbb = Math.min(MAX_BB_LEVEL, p.beforeSbb + remBb);
        } else {
            p.afterSbb = p.beforeSbb;
        }
        return p;
    }

    public static EnhancePlan previewAutoEnhance(List<UnitRow> units, long targetId, String mode, long zel) {
        if (!"exp".equals(mode) && !"imp".equals(mode) && !"bb".equals(mode) && !"all".equals(mode)) {
            throw new IllegalArgumentException("Invalid enhancement mode");
        }
        UnitRow target = findById(units, targetId);
        if (target == null) throw new IllegalArgumentException("Target unit not found");

        EnhancePlan p = new EnhancePlan();
        p.targetId = targetId;
        p.mode = mode;
        p.beforeLvl = Math.max(1, target.unitLvl);
        p.beforeExp = Math.max(0, target.exp);
        p.beforeTotalExp = Math.max(0, target.totalExp);
        p.afterLvl = p.beforeLvl;
        p.afterExp = p.beforeExp;
        p.afterTotalExp = p.beforeTotalExp;

        p.beforeExtHp = target.extHp; p.afterExtHp = target.extHp;
        p.beforeExtAtk = target.extAtk; p.afterExtAtk = target.extAtk;
        p.beforeExtDef = target.extDef; p.afterExtDef = target.extDef;
        p.beforeExtRec = target.extRec; p.afterExtRec = target.extRec;

        p.beforeBb = Math.max(1, target.bbLvl); p.afterBb = p.beforeBb;
        p.beforeSbb = Math.max(0, target.sbbLvl); p.afterSbb = p.beforeSbb;
        p.beforeSp = target.feSp; p.afterSp = target.feSp;

        long remZel = Math.max(0L, zel);
        List<UnitRow> sorted = new ArrayList<UnitRow>(units);
        Collections.sort(sorted, new Comparator<UnitRow>() {
            @Override public int compare(UnitRow a, UnitRow b) {
                return Long.compare(a.userUnitId, b.userUnitId);
            }
        });

        // Standard conservative imp caps if MST cap table isn't loaded locally
        final int impCapHp = 1500, impCapStat = 600;

        for (UnitRow u : sorted) {
            if (u.userUnitId == targetId || !u.isUntouched()) continue;
            if (remZel < ENH_ZEL_PER_MATERIAL) break;

            boolean wantExp = "exp".equals(mode) || "all".equals(mode);
            boolean wantImp = "imp".equals(mode) || "all".equals(mode);
            boolean wantBb = "bb".equals(mode) || "all".equals(mode);

            int metalExp = metalExpGain(u.unitId);
            if (wantExp && metalExp > 0 && p.afterLvl < MAX_LEVEL_CAP) {
                p.afterExp += metalExp;
                p.afterTotalExp += metalExp;
                p.afterLvl = levelForExp(p.afterLvl, p.afterTotalExp);
                p.materialIds.add(u.userUnitId);
                p.expUsed++;
                p.zelCost += ENH_ZEL_PER_MATERIAL;
                remZel -= ENH_ZEL_PER_MATERIAL;
                continue;
            }

            ImpGain imp = impBonus(u.unitId);
            if (wantImp && imp != null) {
                boolean useful = (imp.hp > 0 && p.afterExtHp < impCapHp)
                        || (imp.atk > 0 && p.afterExtAtk < impCapStat)
                        || (imp.def > 0 && p.afterExtDef < impCapStat)
                        || (imp.rec > 0 && p.afterExtRec < impCapStat);
                if (useful) {
                    p.afterExtHp = Math.min(impCapHp, p.afterExtHp + imp.hp);
                    p.afterExtAtk = Math.min(impCapStat, p.afterExtAtk + imp.atk);
                    p.afterExtDef = Math.min(impCapStat, p.afterExtDef + imp.def);
                    p.afterExtRec = Math.min(impCapStat, p.afterExtRec + imp.rec);
                    p.materialIds.add(u.userUnitId);
                    p.impUsed++;
                    p.zelCost += ENH_ZEL_PER_MATERIAL;
                    remZel -= ENH_ZEL_PER_MATERIAL;
                    continue;
                }
            }

            int bbBoost = frogBbBoost(u.unitId);
            if (wantBb && bbBoost > 0) {
                boolean needsBb = p.afterBb < MAX_BB_LEVEL;
                boolean needsSbb = p.afterSbb > 0 && p.afterSbb < MAX_BB_LEVEL;
                if (needsBb || needsSbb) {
                    int rem = bbBoost;
                    if (needsBb) {
                        int g = Math.min(MAX_BB_LEVEL - p.afterBb, rem);
                        p.afterBb += g;
                        rem -= g;
                    }
                    if (rem > 0 && p.afterSbb > 0 && p.afterSbb < MAX_BB_LEVEL) {
                        p.afterSbb = Math.min(MAX_BB_LEVEL, p.afterSbb + rem);
                    }
                    if (u.unitId == 750003) p.afterSp += 30;
                    p.materialIds.add(u.userUnitId);
                    p.bbUsed++;
                    p.zelCost += ENH_ZEL_PER_MATERIAL;
                    remZel -= ENH_ZEL_PER_MATERIAL;
                }
            }
        }

        if (p.materialIds.isEmpty()) {
            throw new IllegalArgumentException("No useful untouched enhancement materials in box");
        }

        p.beforeHp = target.baseHp; p.afterHp = scaleBaseStat(target.baseHp, p.beforeLvl, p.afterLvl);
        p.beforeAtk = target.baseAtk; p.afterAtk = scaleBaseStat(target.baseAtk, p.beforeLvl, p.afterLvl);
        p.beforeDef = target.baseDef; p.afterDef = scaleBaseStat(target.baseDef, p.beforeLvl, p.afterLvl);
        p.beforeRec = target.baseRec; p.afterRec = scaleBaseStat(target.baseRec, p.beforeLvl, p.afterLvl);
        return p;
    }

    public static UnitRow findById(List<UnitRow> units, long userUnitId) {
        for (UnitRow u : units) if (u.userUnitId == userUnitId) return u;
        return null;
    }
}
