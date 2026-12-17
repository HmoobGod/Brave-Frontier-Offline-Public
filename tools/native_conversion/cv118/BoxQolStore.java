package org.bravefrontier.cv29activity;

import android.content.ContentValues;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Atomic SQLite store operating directly on Brave Frontier's real save/gme.sqlite.
 * Creates a recoverable safety backup (save/gme.sqlite.qol_backup) before any write,
 * and re-validates every consumed material inside the transaction before deleting.
 */
final class BoxQolStore {
    private final File dbFile;

    BoxQolStore(File dbFile) {
        this.dbFile = dbFile;
    }

    static final class Snapshot {
        String userId = "";
        String username = "";
        long zel = 0;
        long karma = 0;
        long gems = 0;
        long energy = 99999;
        int maxUnitCount = 9999;
        List<BoxQolEngine.UnitRow> units = new ArrayList<BoxQolEngine.UnitRow>();
    }

    private void backupBeforeWrite() throws IOException {
        File bak = new File(dbFile.getParentFile(), "gme.sqlite.qol_backup");
        try (FileInputStream in = new FileInputStream(dbFile);
             FileOutputStream out = new FileOutputStream(bak, false)) {
            byte[] buf = new byte[65536];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            out.getFD().sync();
        }
    }

    private Set<String> tableColumns(SQLiteDatabase db, String table) {
        Set<String> cols = new HashSet<String>();
        try (Cursor c = db.rawQuery("PRAGMA table_info(" + table + ")", null)) {
            while (c.moveToNext()) cols.add(c.getString(1));
        }
        return cols;
    }

    private static int colInt(Cursor c, Set<String> cols, String name, int def) {
        if (!cols.contains(name)) return def;
        int idx = c.getColumnIndex(name);
        return idx < 0 || c.isNull(idx) ? def : c.getInt(idx);
    }

    private static String colStr(Cursor c, Set<String> cols, String name, String def) {
        if (!cols.contains(name)) return def;
        int idx = c.getColumnIndex(name);
        return idx < 0 || c.isNull(idx) ? def : c.getString(idx);
    }

    Snapshot readSnapshot() throws Exception {
        if (!dbFile.isFile()) throw new IOException("No Brave Frontier save found yet. Launch the game once first.");
        try (SQLiteDatabase db = SQLiteDatabase.openDatabase(dbFile.getPath(), null, SQLiteDatabase.OPEN_READONLY)) {
            return readSnapshotTx(db);
        }
    }

    private Snapshot readSnapshotTx(SQLiteDatabase db) throws Exception {
        Snapshot snap = new Snapshot();
        try (Cursor c = db.rawQuery(
                "SELECT id, username, zel, karma, gems, energy, max_unit_count FROM user_info LIMIT 1", null)) {
            if (!c.moveToFirst()) throw new IOException("No player profile in save/gme.sqlite yet.");
            snap.userId = c.getString(0);
            snap.username = c.isNull(1) ? "" : c.getString(1);
            snap.zel = c.getLong(2);
            snap.karma = c.getLong(3);
            snap.gems = c.getLong(4);
            snap.energy = c.getLong(5);
            snap.maxUnitCount = c.getInt(6);
        }

        Set<Long> deckUnits = new HashSet<Long>();
        try (Cursor c = db.rawQuery(
                "SELECT DISTINCT user_unit_id FROM user_decks WHERE user_id = ?",
                new String[]{ snap.userId })) {
            while (c.moveToNext()) deckUnits.add(c.getLong(0));
        } catch (Exception ignored) { /* table may not exist on very early save */ }

        Set<String> cols = tableColumns(db, "user_units");
        try (Cursor c = db.rawQuery(
                "SELECT * FROM user_units WHERE user_id = ? ORDER BY user_unit_id ASC",
                new String[]{ snap.userId })) {
            int idIdx = c.getColumnIndexOrThrow("user_unit_id");
            int unitIdIdx = c.getColumnIndexOrThrow("unit_id");
            int typeIdx = c.getColumnIndexOrThrow("unit_type_id");
            while (c.moveToNext()) {
                BoxQolEngine.UnitRow u = new BoxQolEngine.UnitRow();
                u.userUnitId = c.getLong(idIdx);
                u.unitId = c.getInt(unitIdIdx);
                u.unitTypeId = c.getInt(typeIdx);
                u.unitLvl = Math.max(1, colInt(c, cols, "unit_lvl", 1));
                u.exp = colInt(c, cols, "exp", 0);
                u.totalExp = colInt(c, cols, "total_exp", 0);
                u.baseHp = colInt(c, cols, "base_hp", 0);
                u.baseAtk = colInt(c, cols, "base_atk", 0);
                u.baseDef = colInt(c, cols, "base_def", 0);
                u.baseRec = colInt(c, cols, "base_rec", 0);
                u.extHp = colInt(c, cols, "ext_hp", 0);
                u.extAtk = colInt(c, cols, "ext_atk", 0);
                u.extDef = colInt(c, cols, "ext_def", 0);
                u.extRec = colInt(c, cols, "ext_rec", 0);
                u.bbLvl = Math.max(1, colInt(c, cols, "bb_lvl", 1));
                u.sbbLvl = colInt(c, cols, "sbb_lvl", 0);
                u.favoriteFlg = colInt(c, cols, "favorite_flg", 0);
                u.eqipItemId = colInt(c, cols, "eqip_item_id", 0);
                u.eqipItemId2 = colInt(c, cols, "eqip_item_id2", 0);
                u.sphereExt = colInt(c, cols, "sphere_ext", 0);
                u.feSp = colInt(c, cols, "fe_sp", 0);
                u.omniLevel = colInt(c, cols, "omni_level", 0);
                u.element = colStr(c, cols, "element", "fire");
                u.inDeck = deckUnits.contains(u.userUnitId);
                u.name = BoxQolEngine.knownUnitName(u.unitId);
                snap.units.add(u);
            }
        }
        return snap;
    }

    JSONObject snapshotJson() throws Exception {
        Snapshot s = readSnapshot();
        JSONObject root = new JSONObject();
        root.put("userId", s.userId);
        root.put("username", s.username);
        root.put("zel", s.zel);
        root.put("karma", s.karma);
        root.put("gems", s.gems);
        root.put("energy", s.energy);
        root.put("maxUnitCount", Math.max(s.maxUnitCount, 9999));
        JSONArray arr = new JSONArray();
        for (BoxQolEngine.UnitRow u : s.units) {
            JSONObject o = new JSONObject();
            o.put("userUnitId", u.userUnitId);
            o.put("unitId", u.unitId);
            o.put("unitTypeId", u.unitTypeId);
            o.put("typeName", u.typeName());
            o.put("name", u.displayName());
            o.put("unitLvl", u.unitLvl);
            o.put("exp", u.exp);
            o.put("totalExp", u.totalExp);
            o.put("baseHp", u.baseHp);
            o.put("baseAtk", u.baseAtk);
            o.put("baseDef", u.baseDef);
            o.put("baseRec", u.baseRec);
            o.put("extHp", u.extHp);
            o.put("extAtk", u.extAtk);
            o.put("extDef", u.extDef);
            o.put("extRec", u.extRec);
            o.put("bbLvl", u.bbLvl);
            o.put("sbbLvl", u.sbbLvl);
            o.put("favorite", u.favoriteFlg != 0);
            o.put("equipped", u.eqipItemId != 0 || u.eqipItemId2 != 0);
            o.put("inDeck", u.inDeck);
            o.put("untouched", u.isUntouched());
            o.put("protected", u.isProtected());
            o.put("invested", u.isInvested());
            o.put("reason", u.protectionReason());
            o.put("element", u.element);
            o.put("feSp", u.feSp);
            arr.put(o);
        }
        root.put("units", arr);
        return root;
    }

    void toggleFavorite(long userUnitId) throws Exception {
        backupBeforeWrite();
        try (SQLiteDatabase db = SQLiteDatabase.openDatabase(dbFile.getPath(), null, SQLiteDatabase.OPEN_READWRITE)) {
            db.beginTransactionNonExclusive();
            try {
                Snapshot snap = readSnapshotTx(db);
                BoxQolEngine.UnitRow u = BoxQolEngine.findById(snap.units, userUnitId);
                if (u == null) throw new IllegalArgumentException("Unit not found");
                ContentValues cv = new ContentValues();
                cv.put("favorite_flg", u.favoriteFlg == 0 ? 1 : 0);
                int updated = db.update("user_units", cv, "user_unit_id=? AND user_id=?",
                        new String[]{ String.valueOf(userUnitId), snap.userId });
                if (updated != 1) throw new IllegalStateException("Favorite update mismatch");
                db.setTransactionSuccessful();
            } finally {
                db.endTransaction();
            }
        }
    }

    JSONObject previewFusionJson(long targetId, int quantity) throws Exception {
        Snapshot snap = readSnapshot();
        BoxQolEngine.FusionPlan p = BoxQolEngine.previewDuplicateFusion(snap.units, targetId, quantity, snap.zel);
        JSONObject o = new JSONObject();
        o.put("targetId", p.targetId);
        o.put("quantity", p.quantity);
        o.put("maxQuantity", p.maxQuantity);
        o.put("zelCost", p.zelCost);
        o.put("gainedExp", p.gainedExp);
        o.put("beforeLvl", p.beforeLvl); o.put("afterLvl", p.afterLvl);
        o.put("beforeBb", p.beforeBb); o.put("afterBb", p.afterBb);
        o.put("beforeSbb", p.beforeSbb); o.put("afterSbb", p.afterSbb);
        o.put("beforeHp", p.beforeHp); o.put("afterHp", p.afterHp);
        o.put("beforeAtk", p.beforeAtk); o.put("afterAtk", p.afterAtk);
        o.put("beforeDef", p.beforeDef); o.put("afterDef", p.afterDef);
        o.put("beforeRec", p.beforeRec); o.put("afterRec", p.afterRec);
        JSONArray ids = new JSONArray();
        for (Long id : p.materialIds) ids.put(id.longValue());
        o.put("ids", ids);
        return o;
    }

    void commitFusion(long targetId, int quantity, String expectedIdsJson) throws Exception {
        JSONArray expArr = new JSONArray(expectedIdsJson);
        List<Long> expectedIds = new ArrayList<Long>(expArr.length());
        for (int i = 0; i < expArr.length(); i++) expectedIds.add(expArr.getLong(i));

        backupBeforeWrite();
        try (SQLiteDatabase db = SQLiteDatabase.openDatabase(dbFile.getPath(), null, SQLiteDatabase.OPEN_READWRITE)) {
            db.beginTransactionNonExclusive();
            try {
                Snapshot snap = readSnapshotTx(db);
                BoxQolEngine.FusionPlan p = BoxQolEngine.previewDuplicateFusion(snap.units, targetId, quantity, snap.zel);
                if (!p.materialIds.equals(expectedIds)) {
                    throw new IllegalStateException("Material unit list changed; please re-review before confirming.");
                }
                ContentValues cv = new ContentValues();
                cv.put("unit_lvl", p.afterLvl);
                cv.put("exp", p.afterExp);
                cv.put("total_exp", p.afterTotalExp);
                cv.put("base_hp", p.afterHp);
                cv.put("base_atk", p.afterAtk);
                cv.put("base_def", p.afterDef);
                cv.put("base_rec", p.afterRec);
                cv.put("bb_lvl", p.afterBb);
                cv.put("sbb_lvl", p.afterSbb);
                int updated = db.update("user_units", cv, "user_unit_id=? AND user_id=?",
                        new String[]{ String.valueOf(targetId), snap.userId });
                if (updated != 1) throw new IllegalStateException("Target unit update failed");

                for (Long mid : p.materialIds) {
                    int del = db.delete("user_units", "user_unit_id=? AND user_id=? AND favorite_flg=0",
                            new String[]{ String.valueOf(mid), snap.userId });
                    if (del != 1) throw new IllegalStateException("Material deletion safety check failed for #" + mid);
                }

                db.execSQL("UPDATE user_info SET zel = MAX(0, zel - ?) WHERE id = ?",
                        new Object[]{ p.zelCost, snap.userId });
                db.setTransactionSuccessful();
            } finally {
                db.endTransaction();
            }
        }
    }

    JSONObject previewEnhanceJson(long targetId, String mode) throws Exception {
        Snapshot snap = readSnapshot();
        BoxQolEngine.EnhancePlan p = BoxQolEngine.previewAutoEnhance(snap.units, targetId, mode, snap.zel);
        JSONObject o = new JSONObject();
        o.put("targetId", p.targetId);
        o.put("mode", p.mode);
        o.put("expUsed", p.expUsed);
        o.put("impUsed", p.impUsed);
        o.put("bbUsed", p.bbUsed);
        o.put("zelCost", p.zelCost);
        o.put("beforeLvl", p.beforeLvl); o.put("afterLvl", p.afterLvl);
        o.put("beforeBb", p.beforeBb); o.put("afterBb", p.afterBb);
        o.put("beforeSbb", p.beforeSbb); o.put("afterSbb", p.afterSbb);
        o.put("beforeExtHp", p.beforeExtHp); o.put("afterExtHp", p.afterExtHp);
        o.put("beforeExtAtk", p.beforeExtAtk); o.put("afterExtAtk", p.afterExtAtk);
        o.put("beforeExtDef", p.beforeExtDef); o.put("afterExtDef", p.afterExtDef);
        o.put("beforeExtRec", p.beforeExtRec); o.put("afterExtRec", p.afterExtRec);
        JSONArray ids = new JSONArray();
        for (Long id : p.materialIds) ids.put(id.longValue());
        o.put("ids", ids);
        return o;
    }

    void commitEnhance(long targetId, String mode, String expectedIdsJson) throws Exception {
        JSONArray expArr = new JSONArray(expectedIdsJson);
        List<Long> expectedIds = new ArrayList<Long>(expArr.length());
        for (int i = 0; i < expArr.length(); i++) expectedIds.add(expArr.getLong(i));

        backupBeforeWrite();
        try (SQLiteDatabase db = SQLiteDatabase.openDatabase(dbFile.getPath(), null, SQLiteDatabase.OPEN_READWRITE)) {
            db.beginTransactionNonExclusive();
            try {
                Snapshot snap = readSnapshotTx(db);
                BoxQolEngine.EnhancePlan p = BoxQolEngine.previewAutoEnhance(snap.units, targetId, mode, snap.zel);
                if (!p.materialIds.equals(expectedIds)) {
                    throw new IllegalStateException("Enhancement material list changed; please re-review.");
                }
                Set<String> cols = tableColumns(db, "user_units");
                ContentValues cv = new ContentValues();
                cv.put("unit_lvl", p.afterLvl);
                cv.put("exp", p.afterExp);
                cv.put("total_exp", p.afterTotalExp);
                cv.put("base_hp", p.afterHp);
                cv.put("base_atk", p.afterAtk);
                cv.put("base_def", p.afterDef);
                cv.put("base_rec", p.afterRec);
                cv.put("ext_hp", p.afterExtHp);
                cv.put("ext_atk", p.afterExtAtk);
                cv.put("ext_def", p.afterExtDef);
                cv.put("ext_rec", p.afterExtRec);
                cv.put("bb_lvl", p.afterBb);
                cv.put("sbb_lvl", p.afterSbb);
                if (cols.contains("fe_sp")) cv.put("fe_sp", p.afterSp);
                int updated = db.update("user_units", cv, "user_unit_id=? AND user_id=?",
                        new String[]{ String.valueOf(targetId), snap.userId });
                if (updated != 1) throw new IllegalStateException("Target enhancement update failed");

                for (Long mid : p.materialIds) {
                    int del = db.delete("user_units", "user_unit_id=? AND user_id=? AND favorite_flg=0",
                            new String[]{ String.valueOf(mid), snap.userId });
                    if (del != 1) throw new IllegalStateException("Fodder deletion safety check failed for #" + mid);
                }

                db.execSQL("UPDATE user_info SET zel = MAX(0, zel - ?) WHERE id = ?",
                        new Object[]{ p.zelCost, snap.userId });
                db.setTransactionSuccessful();
            } finally {
                db.endTransaction();
            }
        }
    }
}
