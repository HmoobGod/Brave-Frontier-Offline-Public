package org.bravefrontier.cv29activity;
/** Pinned community server guest contract, no fabricated credentials. */
final class GuestPolicy {
    private GuestPolicy(){}
    static boolean accept(Object status,Object statusNo,Object user,Object token){
        if(!"successful".equals(status)||!"0".equals(statusNo)||!(user instanceof String)||!(token instanceof String))return false;
        return ((String)user).matches("[A-Za-z0-9]{8}")&&((String)token).matches("[0-9a-f]{32}");
    }
}
