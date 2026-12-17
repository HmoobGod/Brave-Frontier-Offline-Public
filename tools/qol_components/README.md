# Standalone inventory quality-of-life component

An original generic C++17 view model for a unit collection game, with no game-specific code, artwork, layout, assets or binaries. The source is separate from the installed Android application. The owner-confirmed working energy refill must not be changed by a visual adapter.

## Interface contract

1. **Energy:** bind the visible label to `energy_counter_text(actualEnergy, unlimitedPolicyActive, glyphAvailable)`. The underlying energy remains numeric and is never set by this function. Display `∞` only when the unlimited policy is active; use `Unlimited` if the rendered font cannot show the glyph. Other numeric checks, deductions, timers, settlement and persistence remain unchanged. Test actual font and screen fit in the authorized application.
2. **Unit Box:** retain one exact persistent record per owned copy. Group cards by exact evolution/form ID and stable type ID, not by family, label or rarity. Render the group's representative portrait in the middle, `×N` in its top corner, and the readable type label in a dedicated strip beneath the portrait (not baked into art). The count is all owned copies, including protected copies. Expand a stack to inspect/select individual copies, ordered by level and stable ID. Use the grouped/individual toggle and search by name or typing. Grouping makes navigation more compact; it does not increase actual capacity or remove any owned unit.
3. **Fusion:** choose a target first. Display a group's eligible count separately from its total. Quantity selection chooses the lowest-level then lowest-ID eligible copies and skips the target, locked, favorite, assigned, equipped, progressed, unknown-protection and otherwise ineligible copies. Explicit individual selection may include progressed but otherwise eligible copies; the host must show an explicit investment warning and require confirmation. All other protections apply to both paths. The owner can remove individual picks before confirming. The host supplies its own true material limit and computes the existing fusion preview/cost; the module never consumes a unit or charges a cost.
4. **Fail closed:** adapters must populate exact ownership IDs, form, type, label, and authoritative protection/eligibility including all investment fields. Default unknown protection is not selectable and unknown/inconsistent identity fails validation. Build an immutable target-bound snapshot with a monotonic revision covering ownership/protection/target-dependent game rules. In the application's authorized transaction, reconstruct a fresh snapshot, revalidate, then execute existing fusion using only returned owned IDs. Do not trust client labels or boolean flags on the authority side, do not auto-spend or auto-fuse, and reject stale selections. Rebuild the display from committed state after success; on failure keep the prior inventory unchanged. No save migration is necessary for this presentation model.

## Validation

```
c++ -std=c++17 -Wall -Wextra -Wpedantic -Werror -O2 test_inventory_qol.cpp -o /tmp/inventory-qol-test
/tmp/inventory-qol-test
```

Expected: 61 checks PASS, including 5001 owned units, same-form different typings, separate evolved forms, actual numeric display fallback, exact copy expansion, protected and progressed units, stable ordering, target exclusion, multi-stack selection, quantity limit, cancellation of individual picks, stale and duplicate IDs, and unchanged ownership. This is a host model test, not Android or a live-game test. The generic model uses ASCII-case-insensitive search; the actual application's locale-aware search should be passed through by its UI adapter as appropriate.

The included visual prototype uses only synthetic test data and an original design. It illustrates the render contract, not a native integration, APK or reproduction of an existing game's UI.

Optional browser suite: `python test_preview.py` (requires Playwright's installed Chromium, or `CHROMIUM_PATH` pointing to a working local binary). It checks navigation, the typing strip, selection and removal across 320/393/800px widths. At this checkpoint JS syntax and Python compilation passed, but the Chromium executable was unavailable; the browser suite was not completed. AddressSanitizer/UndefinedBehaviorSanitizer also passed all 61 C++ checks with leak detection disabled because the host ptrace environment does not support LeakSanitizer.
