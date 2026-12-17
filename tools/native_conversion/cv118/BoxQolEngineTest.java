package org.bravefrontier.cv29activity;

import java.util.ArrayList;
import java.util.List;

/** Host JDK regression test for CV118 BoxQolEngine (stacking, search, unlimited fusion, auto-enhance). */
public final class BoxQolEngineTest {
    private static int checks = 0;

    private static void check(boolean cond, String msg) {
        if (!cond) throw new AssertionError("FAIL: " + msg);
        checks++;
    }

    private static BoxQolEngine.UnitRow makeUnit(long id, int unitId, int typeId) {
        BoxQolEngine.UnitRow u = new BoxQolEngine.UnitRow();
        u.userUnitId = id;
        u.unitId = unitId;
        u.unitTypeId = typeId;
        u.unitLvl = 1;
        u.exp = 0;
        u.totalExp = 0;
        u.baseHp = 1000; u.baseAtk = 400; u.baseDef = 350; u.baseRec = 300;
        u.bbLvl = 1;
        u.element = "fire";
        u.name = BoxQolEngine.knownUnitName(unitId);
        return u;
    }

    public static void main(String[] args) {
        List<BoxQolEngine.UnitRow> units = new ArrayList<BoxQolEngine.UnitRow>();

        // 55 untouched Vargas (Anima) + 1 favorited + 1 in-deck + 1 equipped + 1 leveled
        for (int i = 0; i < 55; i++) units.add(makeUnit(1000 + i, 10011, 2));

        BoxQolEngine.UnitRow fav = makeUnit(2001, 10011, 2); fav.favoriteFlg = 1; units.add(fav);
        BoxQolEngine.UnitRow deck = makeUnit(2002, 10011, 2); deck.inDeck = true; units.add(deck);
        BoxQolEngine.UnitRow gear = makeUnit(2003, 10011, 2); gear.eqipItemId = 50001; units.add(gear);
        BoxQolEngine.UnitRow leveled = makeUnit(2004, 10011, 2); leveled.unitLvl = 12; units.add(leveled);

        // Enhancement fodder: 2 Metal Crystals (20004), 2 Almighty Imps (50612), 2 Burst Frogs (20301)
        units.add(makeUnit(3001, 20004, 1));
        units.add(makeUnit(3002, 20004, 1));
        units.add(makeUnit(3003, 50612, 1));
        units.add(makeUnit(3004, 50612, 1));
        units.add(makeUnit(3005, 20301, 1));
        units.add(makeUnit(3006, 20301, 1));
        // Favorited Burst Frog must NEVER be consumed
        BoxQolEngine.UnitRow favFrog = makeUnit(3007, 20301, 1); favFrog.favoriteFlg = 1; units.add(favFrog);

        // 1. Stacking: 55 untouched copies collapse into 1 card; 4 protected/leveled stay separate
        List<BoxQolEngine.StackCard> vargasCards = BoxQolEngine.buildCards(units, "Vargas", "quantity");
        check(vargasCards.size() == 5, "expected 1 stack + 4 individual Vargas cards, got " + vargasCards.size());
        check(vargasCards.get(0).units.size() == 55, "top stack should have 55 untouched copies");
        check(vargasCards.get(0).lead().isUntouched(), "stack lead must be untouched");

        // 2. Name search excludes non-matching units
        List<BoxQolEngine.StackCard> impCards = BoxQolEngine.buildCards(units, "Arton", "name");
        check(impCards.size() == 1 && impCards.get(0).units.size() == 2, "search for Arton should return 2 imps");

        // 3. Unlimited-material duplicate fusion (50 copies at once — well above native 5-slot cap!)
        BoxQolEngine.FusionPlan fp = BoxQolEngine.previewDuplicateFusion(units, 1000, 50, 100000);
        check(fp.quantity == 50 && fp.materialIds.size() == 50, "should allow 50-duplicate fusion");
        check(!fp.materialIds.contains(1000L), "target must never be in materialIds");
        check(!fp.materialIds.contains(2001L) && !fp.materialIds.contains(2002L)
                && !fp.materialIds.contains(2003L) && !fp.materialIds.contains(2004L),
                "protected/leveled copies must never be in materialIds");
        check(fp.afterLvl > fp.beforeLvl, "fusion must increase level");
        check(fp.afterBb == BoxQolEngine.MAX_BB_LEVEL, "50 duplicates must cap BB at 10");
        check(fp.zelCost == 50 * BoxQolEngine.DUP_ZEL_PER_COPY, "zel cost exact");

        // 4. Auto Enhance (all) consumes only useful untouched EXP/Imp/BB fodder, never favorited frog or wasted 2nd crystal
        BoxQolEngine.EnhancePlan ep = BoxQolEngine.previewAutoEnhance(units, 1000, "all", 100000);
        check(ep.expUsed == 1 && ep.afterLvl == BoxQolEngine.MAX_LEVEL_CAP, "1 Metal Crystal caps level without wasting 2nd");
        check(ep.impUsed == 2, "expected 2 Almighty Imps used");
        check(ep.bbUsed == 2, "expected 2 untouched Burst Frogs used");
        check(!ep.materialIds.contains(3002L), "2nd Metal Crystal must not be wasted once max level reached");
        check(!ep.materialIds.contains(3007L), "favorited Burst Frog must never be consumed");
        check(ep.afterExtHp == 300 && ep.afterExtAtk == 120, "2 Artons should add +300 HP and +120 ATK");
        check(ep.afterBb == 3, "2 Burst Frogs should raise BB from 1 to 3");

        // 5. Reject out-of-range quantity
        boolean rejected = false;
        try { BoxQolEngine.previewDuplicateFusion(units, 1000, 55, 100000); } catch (IllegalArgumentException e) { rejected = true; }
        check(rejected, "should reject quantity > eligible count (54)");

        System.out.println("PASS: " + checks + " CV118 BoxQolEngine host checks verified");
    }
}
