/* CV126: every base unit gets the fusion screen's existing 99-material mode, which the
 * game keeps for maxed Omni units. The original check still runs; only its result is
 * widened. The server already accepts a list of that length. */
static void (*cv126_orig_check)(void *);
static void cv126_check(void *self) {
    cv126_orig_check(self);
    if (*(void **)((char *)self + 0x408)) { /* a base unit is chosen */
        *((unsigned char *)self + 0x42c) = 1;
        *(int *)((char *)self + 0x430) = 99;
    }
}
static int cv126_bind(void) {
    *(void **)(&cv126_orig_check) =
        sym(game_handle, "_ZN22UnitMixElemSelectScene20checkMixAllSelectFlgEv", game_base);
    void **slot = (void **)((char *)game_base + 0x2860cc8); /* its only caller goes through here */
    int ready = cv112_at((void *)cv126_orig_check, 0x1c0582c) &&
        cv112_word(0x1c058f0, 0x3910b268u) && /* strb w8, [x19, #0x42c] */
        cv112_word(0x1c058f4, 0xb9043269u) && /* str w9, [x19, #0x430] */
        *slot == (void *)cv126_orig_check;
    if (ready) {
        uintptr_t size = (uintptr_t)sysconf(_SC_PAGESIZE);
        void *page = (void *)((uintptr_t)slot & ~(size - 1));
        ready = !mprotect(page, size, PROT_READ | PROT_WRITE);
        if (ready) {
            *slot = (void *)cv126_check;
            if (mprotect(page, size, PROT_READ)) logline("NOTE CV126: relocation page left writable");
        }
    }
    logline(ready ? "PASS CV126: 99-material fusion open to every unit"
                  : "NOTE CV126: fusion unlock inactive; original limits retained");
    return 1;
}
