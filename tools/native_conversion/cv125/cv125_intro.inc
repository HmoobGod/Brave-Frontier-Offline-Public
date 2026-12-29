/* CV125: after a quest, treat a first-time unit like an owned one, so the original
 * MissionResultUnitScene skips its introduction screen. Only the transient result
 * flag is cleared, the same store the original makes just before that screen. */
static void (*cv125_orig_update)(void *);
static void cv125_update(void *self) {
    if (*(int *)((char *)self + 0x338) == 4) { /* state 4: waiting to leave this unit */
        unsigned char *unit = *(unsigned char **)((char *)self + 0x360);
        if (unit) unit[0x48] = 0;
    }
    cv125_orig_update(self);
}
static int cv125_bind(void) {
    *(void **)(&cv125_orig_update) = sym(game_handle, "_ZN22MissionResultUnitScene11updateEventEv", game_base);
    void **slot = (void **)((char *)game_base + 0x27a8e48);
    int ready = cv112_at((void *)cv125_orig_update, 0x18e6f34) &&
        cv112_word(0x18e72f4, 0xb9435660u) && /* ldr w0, [x19, #0x354] */
        cv112_word(0x18e736c, 0xf941b268u) && /* ldr x8, [x19, #0x360] */
        cv112_word(0x18e7370, 0x39412108u) && /* ldrb w8, [x8, #0x48] */
        cv112_word(0x18e7374, 0x34001328u) && /* cbz w8, owned-unit path */
        *slot == (void *)cv125_orig_update;
    if (ready) {
        uintptr_t size = (uintptr_t)sysconf(_SC_PAGESIZE);
        void *page = (void *)((uintptr_t)slot & ~(size - 1));
        ready = !mprotect(page, size, PROT_READ | PROT_WRITE);
        if (ready) {
            *slot = (void *)cv125_update;
            if (mprotect(page, size, PROT_READ)) logline("NOTE CV125: vtable page left writable");
        }
    }
    logline(ready ? "PASS CV125: quest unit introduction skip bound"
                  : "NOTE CV125: unit introduction skip inactive; original screens retained");
    return 1;
}
