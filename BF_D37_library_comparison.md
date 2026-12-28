# D37: audited library versus the second copy

Date: 2026-12-28. Parent: 9c61dbcf6cfe346699849988f0e29cbcb6885988. Read-only static comparison.

## Inputs
- APK archive supplied by owner, SHA-256 bfe8d2141280ac51debdd819ec0bebbc6844bf8249474d9fbdf361f8192b8241. It differs from the D2 APK hash (346d2947...), but its arm64-v8a/libgame.so is SHA-256 076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95: exactly the D1-D34 library.
- Second copy, SHA-256 17b833e2519856a3a6d017c8f246b29db5147ae78b971716090fd78563e94266.

## Differences (22,301 bytes: .text 20,649, .rodata 1,640, .plt 12)
- The second copy is a modified client. It has new code in formerly zero regions, redirected branches and patched instructions.
- Its strings reference BF Revived hosts (api.bfrevive.net, cdn.bfrevive.net) and a different embedded certificate.
- Three PLT entries (glDrawArrays, glDrawElements, glBindFramebuffer) and CCDirector::getSpeedFactor are redirected. The behaviour of the added code was not analysed.
- It is not suitable as an offline baseline without further work: it references remote hosts.

## Effect on D36
- On the audited library the eight D34 counts also reproduce (34).
- The manager setter, destructors, evacuation setter and resetBattleState show no byte differences, so the D36 lifetime observations apply to the audited library.
- One BattleManager constructor call differs: the original calls BattleLog::clear; the second copy redirects it.

Runtime behaviour: NOT TESTED. No binary was modified.
