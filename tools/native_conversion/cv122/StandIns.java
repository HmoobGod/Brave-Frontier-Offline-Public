package org.bravefrontier.cv29activity;

/** Pictures used when the game asks for one that no local catalog holds. No network. */
final class StandIns {
    interface Source { java.io.InputStream open(String name) throws java.io.IOException; }
    static final int COUNT=4, BLANK_PNG=0, BLANK_JPG=1, VILLAGE_JPG=2, VILLAGE_PNG=3;
    private static final int CAP=1024*1024;
    /** Set once the original game package's assets are attached. */
    static volatile Source assets;
    private static final String PNG="iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAYAAABytg0kAAAAC0lEQVR42mNgQAcAABIAAeRVjecAAAAASUVORK5CYII=";
    private static final String JPG="/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDABALDA4MChAODQ4SERATGCgaGBYWGDEjJR0oOjM9PDkzODdASFxOQERXRTc4UG1RV19iZ2hnPk1xeXBkeFxlZ2P/2wBDARESEhgVGC8aGi9jQjhCY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2P/wAARCAACAAIDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAf/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFAEBAAAAAAAAAAAAAAAAAAAAAP/EABQRAQAAAAAAAAAAAAAAAAAAAAD/2gAMAwEAAhEDEQA/AJ+AD//Z";
    static boolean image(String name){return name.endsWith(".png")||name.endsWith(".jpg");}
    static int slot(String name){
        if(name.equals("content/_dlcbundle/MapVillage/MapVillage_320x289.jpg"))return VILLAGE_JPG;
        if(name.equals("content/_dlcbundle/MapVillage/MapVillage_640x384.png"))return VILLAGE_PNG;
        return name.endsWith(".jpg")?BLANK_JPG:BLANK_PNG;
    }
    static byte[] read(int slot)throws java.io.IOException{
        if(slot==VILLAGE_JPG)return packaged("MapVillage_320x289.jpg",JPG);
        if(slot==VILLAGE_PNG)return packaged("MapVillage_640x384.png",PNG);
        if(slot==BLANK_PNG)return java.util.Base64.getDecoder().decode(PNG);
        if(slot==BLANK_JPG)return java.util.Base64.getDecoder().decode(JPG);
        throw new java.io.IOException("stand-in slot");
    }
    private static byte[] packaged(String name,String blank){
        Source source=assets;
        if(source!=null)try(java.io.InputStream in=source.open(name)){
            java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();byte[] buffer=new byte[8192];
            for(int n;(n=in.read(buffer))!=-1;){if(out.size()+n>CAP)throw new java.io.IOException("stand-in size");out.write(buffer,0,n);}
            if(out.size()>0)return out.toByteArray();
        }catch(java.io.IOException|RuntimeException missing){/* fall back to the blank picture */}
        return java.util.Base64.getDecoder().decode(blank);
    }
}
