package org.bravefrontier.offline;

import android.content.Context;
import android.content.res.AssetManager;
import android.webkit.WebResourceResponse;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Enumeration;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/**
 * Private on-device importer and zero-copy ZipFile resolver for original Brave Frontier
 * asset archives (e.g. CV104_full_signed.apk or recovered.zip). Keeps proprietary assets
 * strictly private on the user's device and outside the public repository.
 */
final class OriginalAssetPack {
    private static final class SourceRef {
        final ZipFile zip;
        final String entryName;
        SourceRef(ZipFile zip, String entryName) {
            this.zip = zip;
            this.entryName = entryName;
        }
    }

    private final File packDir;
    private final List<ZipFile> openZips = new ArrayList<ZipFile>();
    private final Map<String, SourceRef> byPath = new HashMap<String, SourceRef>();
    private final Map<String, SourceRef> byBase = new HashMap<String, SourceRef>();

    OriginalAssetPack(Context ctx) {
        this.packDir = new File(ctx.getFilesDir(), "bf-original-assets");
        reloadIndex();
    }

    synchronized int indexedCount() {
        return byBase.size();
    }

    synchronized void close() {
        for (ZipFile z : openZips) {
            try { z.close(); } catch (IOException ignored) {}
        }
        openZips.clear();
        byPath.clear();
        byBase.clear();
    }

    synchronized int importFromStream(InputStream in) throws IOException {
        if (!packDir.isDirectory() && !packDir.mkdirs()) {
            throw new IOException("Cannot create private asset directory");
        }
        File tmp = new File(packDir, "imported.tmp");
        try (FileOutputStream out = new FileOutputStream(tmp, false)) {
            byte[] buf = new byte[65536];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            out.getFD().sync();
        }

        // Validate it is a real ZIP/APK and extract any nested offline-*.zip packs for fast lookup
        List<File> extractedNested = new ArrayList<File>();
        try (ZipFile zf = new ZipFile(tmp)) {
            int nestedIdx = 0;
            Enumeration<? extends ZipEntry> en = zf.entries();
            while (en.hasMoreElements()) {
                ZipEntry e = en.nextElement();
                if (e.isDirectory()) continue;
                String name = e.getName().toLowerCase(Locale.ROOT);
                if (name.endsWith(".zip") && (name.startsWith("assets/") || name.contains("recover") || name.contains("bulk") || name.contains("content"))) {
                    File nf = new File(packDir, "nested_" + (nestedIdx++) + ".zip");
                    try (InputStream zin = zf.getInputStream(e);
                         FileOutputStream nout = new FileOutputStream(nf, false)) {
                        byte[] buf = new byte[65536];
                        int r;
                        while ((r = zin.read(buf)) > 0) nout.write(buf, 0, r);
                    }
                    extractedNested.add(nf);
                }
            }
        } catch (IOException badZip) {
            tmp.delete();
            throw new IOException("Selected file is not a valid APK/ZIP archive.");
        }

        close();
        // Clean old nested zips not in the new set
        File[] existing = packDir.listFiles();
        if (existing != null) {
            for (File f : existing) {
                if (f.getName().startsWith("nested_") && !extractedNested.contains(f)) f.delete();
            }
        }
        File primary = new File(packDir, "primary.pack");
        if (primary.exists()) primary.delete();
        if (!tmp.renameTo(primary)) {
            throw new IOException("Could not commit imported asset archive.");
        }
        reloadIndex();
        return indexedCount();
    }

    synchronized void reloadIndex() {
        close();
        if (!packDir.isDirectory()) return;
        File[] files = packDir.listFiles();
        if (files == null) return;
        for (File f : files) {
            if (!f.isFile()) continue;
            String n = f.getName();
            if (!n.equals("primary.pack") && !n.startsWith("nested_")) continue;
            try {
                ZipFile zf = new ZipFile(f);
                openZips.add(zf);
                Enumeration<? extends ZipEntry> en = zf.entries();
                while (en.hasMoreElements()) {
                    ZipEntry e = en.nextElement();
                    if (e.isDirectory()) continue;
                    String ename = e.getName();
                    if (!isMediaAsset(ename)) continue;
                    String norm = normalizePath(ename);
                    SourceRef ref = new SourceRef(zf, ename);
                    byPath.putIfAbsent(norm, ref);
                    int slash = norm.lastIndexOf('/');
                    String base = slash >= 0 ? norm.substring(slash + 1) : norm;
                    byBase.putIfAbsent(base, ref);
                }
            } catch (IOException ignored) {}
        }
    }

    private static boolean isMediaAsset(String name) {
        String low = name.toLowerCase(Locale.ROOT);
        return low.endsWith(".png") || low.endsWith(".jpg") || low.endsWith(".jpeg")
                || low.endsWith(".webp") || low.endsWith(".mp3") || low.endsWith(".ogg") || low.endsWith(".wav");
    }

    private static String normalizePath(String p) {
        String s = p.replace('\\', '/').toLowerCase(Locale.ROOT);
        if (s.startsWith("assets/")) s = s.substring(7);
        while (s.startsWith("/")) s = s.substring(1);
        return s;
    }

    private static boolean apkHasAsset(AssetManager am, String relPath) {
        try (InputStream s = am.open(relPath)) {
            return true;
        } catch (IOException missing) {
            return false;
        }
    }

    private static String mimeFor(String path) {
        String low = path.toLowerCase(Locale.ROOT);
        if (low.endsWith(".png")) return "image/png";
        if (low.endsWith(".jpg") || low.endsWith(".jpeg")) return "image/jpeg";
        if (low.endsWith(".webp")) return "image/webp";
        if (low.endsWith(".mp3")) return "audio/mpeg";
        if (low.endsWith(".ogg")) return "audio/ogg";
        if (low.endsWith(".wav")) return "audio/wav";
        return "application/octet-stream";
    }

    synchronized WebResourceResponse interceptMissing(AssetManager apkAssets, String relPath) {
        if (relPath == null || !relPath.startsWith("content/") || byBase.isEmpty()) return null;
        if (apkHasAsset(apkAssets, relPath)) return null;
        String norm = normalizePath(relPath);
        SourceRef ref = byPath.get(norm);
        if (ref == null) {
            int slash = norm.lastIndexOf('/');
            String base = slash >= 0 ? norm.substring(slash + 1) : norm;
            ref = byBase.get(base);
        }
        if (ref == null) return null;
        try {
            ZipEntry entry = ref.zip.getEntry(ref.entryName);
            if (entry == null) return null;
            // Read entry bytes cleanly so stream stays safe across concurrent WebView threads
            byte[] data;
            try (InputStream zin = ref.zip.getInputStream(entry)) {
                java.io.ByteArrayOutputStream bos = new java.io.ByteArrayOutputStream();
                byte[] buf = new byte[16384];
                int r;
                while ((r = zin.read(buf)) > 0) bos.write(buf, 0, r);
                data = bos.toByteArray();
            }
            return new WebResourceResponse(mimeFor(ref.entryName), null, new ByteArrayInputStream(data));
        } catch (IOException e) {
            return null;
        }
    }
}
