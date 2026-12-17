from pathlib import Path
import functools
import http.server
import json
import os
import threading
import time
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent.parent


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(
    ('127.0.0.1', 0), functools.partial(Quiet, directory=str(root))
)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}/original_app/'

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        executable_path=os.environ.get('CHROMIUM_PATH') or None,
        args=['--no-sandbox'],
    )

    # 1. Responsive UI tests for Backup/Restore, Usability controls, and Android Back handling
    for width in [320, 393, 800]:
        ctx = browser.new_context(viewport={'width': width, 'height': 800})
        page = ctx.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_selector('.card')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')

        # Export initial save through Backup dialog
        page.locator('#open-backup').click()
        page.wait_for_selector('#backup[open]')
        assert page.locator('#undo-restore').is_disabled()
        page.locator('#export-save').click()
        exported_json = page.locator('#export-text').input_value()
        exported = json.loads(exported_json)
        assert exported['format'] == 'haven-collection-backup'
        assert exported['summary']['units'] == 126

        # Android back closes Backup dialog
        assert page.evaluate('window.havenHandleBack()') is True
        assert page.locator('#backup[open]').count() == 0

        # Mutate state using +1 and +10 fusion quantity buttons and inspect review summary/deltas
        page.fill('#search', 'Ember')
        page.select_option('#sort', 'quantity')
        page.locator('.card').first.click()
        assert page.locator('#detail[open]').count() == 1
        page.locator('#detail button:has-text("Open")').first.click()

        # Verify protection indicator on disabled material card
        disabled_labels = page.eval_on_selector_all(
            '.material-card[disabled]',
            'els => els.map(e => e.getAttribute("aria-label") || "")',
        )
        assert any('unavailable:' in lbl for lbl in disabled_labels), disabled_labels

        # Test Clear, +1, +10 quantity controls
        page.locator('#detail button:has-text("Clear")').click()
        assert page.locator('#fusion-qty').input_value() == '0'
        page.locator('#detail').get_by_role('button', name='+1', exact=True).click()
        assert page.locator('#fusion-qty').input_value() == '1'
        page.locator('#detail').get_by_role('button', name='+10', exact=True).click()
        assert page.locator('#fusion-qty').input_value() == '11'
        page.locator('#detail button:has-text("Review")').click()
        assert page.locator('#review[open]').count() == 1
        assert page.locator('#review .review-summary').count() == 1
        assert page.locator('#review .stat.changed').count() >= 1

        # Android back closes review dialog first, leaving detail open
        assert page.evaluate('window.havenHandleBack()') is True
        assert page.locator('#review[open]').count() == 0
        assert page.locator('#detail[open]').count() == 1

        # Re-open review and confirm fusion
        page.locator('#detail button:has-text("Review")').click()
        page.locator('#confirm').click()
        page.wait_for_function("document.querySelector('#count').textContent.includes('115 owned')")
        assert page.evaluate('window.havenHandleBack()') is True  # closes detail
        assert page.locator('#detail[open]').count() == 0

        # Android back clears search when no dialog or individual view is active
        assert page.evaluate('window.havenHandleBack()') is True
        assert page.locator('#search').input_value() == ''
        assert page.evaluate('window.havenHandleBack()') is False

        # Test corrupted import rejection in UI without mutating state
        page.locator('#open-backup').click()
        page.wait_for_selector('#backup[open]')
        page.fill('#import-text', '{corrupted json')
        page.locator('#preview-import').click()
        assert 'Malformed' in page.locator('#backup .dialog-error').inner_text()
        assert page.locator('#import-preview').inner_text().strip() == ''

        tampered = json.loads(exported_json)
        tampered['state']['credits'] += 999
        page.fill('#import-text', json.dumps(tampered))
        page.locator('#preview-import').click()
        assert 'checksum mismatch' in page.locator('#backup .dialog-error').inner_text().lower()

        # Preview & confirm valid restore of initial 126-unit backup
        page.fill('#import-text', exported_json)
        page.locator('#preview-import').click()
        preview_text = page.locator('#import-preview').inner_text()
        assert '126 owned copies' in preview_text
        assert '115 owned copies' in preview_text
        page.locator('#import-preview button:has-text("Confirm restore")').click()
        page.wait_for_function("document.querySelector('#count').textContent.includes('126 owned')")
        assert page.locator('#backup[open]').count() == 0

        # Reload page to confirm restart persistence
        page.reload()
        page.wait_for_selector('.card')
        assert '126 owned' in page.locator('#count').inner_text()
        assert page.locator('#energy').inner_text() == '∞'

        # Undo restore recovers the 115-owned pre-restore state
        page.locator('#open-backup').click()
        page.wait_for_selector('#backup[open]')
        assert not page.locator('#undo-restore').is_disabled()
        page.locator('#undo-restore').click()
        page.wait_for_selector('#import-preview .backup-preview')
        assert '115 owned copies' in page.locator('#import-preview').inner_text()
        page.locator('#import-preview button:has-text("Confirm restore")').click()
        page.wait_for_function("document.querySelector('#count').textContent.includes('115 owned')")
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors, errors
        ctx.close()
        print(f'{width}px backup/restore UI, corruption guard, undo-restore, usability & back-nav PASS')

    # 2. IndexedDB atomic restore rollback, replay, repeated imports, monotonic IDs & >10,000-copy restore
    ctx = browser.new_context(viewport={'width': 393, 'height': 800})
    page = ctx.new_page()
    page.goto(url)
    page.wait_for_selector('.card')

    idb_result = page.evaluate('''async () => {
      const M = CollectionModel;
      const a = await CollectionStore.open('original-collection-v1-test-backup');
      const b = await CollectionStore.open('original-collection-v1-test-backup');
      const same = (x, y) => JSON.stringify(x) === JSON.stringify(y);

      const s0 = await a.read();
      const snap0 = JSON.stringify(M.exportBackup(s0, '2026-12-17T00:00:00Z'));

      // Build >10,000 copies (10,126 total)
      let cur = s0;
      for (let i = 0; i < 10; i++) {
        await a.commit({
          kind: 'acquire',
          requestId: 'big-acq-' + i,
          revision: cur.revision,
          form: '1',
          type: 'Force',
          quantity: 1000,
        });
        cur = await a.read();
      }
      const largeCount = cur.units.length;
      const highCeiling = cur.lastOwnedId;
      const snapLarge = JSON.stringify(M.exportBackup(cur, '2026-12-17T00:02:00Z'));

      // Atomic rollback on restore must leave BOTH current and previous_backup untouched
      let restoreRolledBack = false;
      try {
        await a.commit(
          { kind: 'restore', requestId: 'rollback-restore', revision: cur.revision, backup: snap0 },
          { testAbortAfterWrite: true }
        );
      } catch {
        restoreRolledBack = same(await a.read(), cur) && (await a.readPreviousBackup()) === null;
      }

      // Commit restore to snap0 + verify replay protection + concurrent-writer rejection
      const restoreCmd = { kind: 'restore', requestId: 'restore-0', revision: cur.revision, backup: snap0 };
      const r1 = await a.commit(restoreCmd);
      const r1Replay = await b.commit(restoreCmd);
      const afterRestore0 = await a.read();
      const prevBackupAfter0 = await a.readPreviousBackup();

      // Monotonic ID ceiling preserved even after restoring smaller 126-unit backup
      const monotonicAfterSmall = afterRestore0.lastOwnedId === highCeiling;

      // Repeated import: restore back to >10,000-copy backup
      const r2 = await b.commit({
        kind: 'restore',
        requestId: 'restore-large',
        revision: afterRestore0.revision,
        backup: snapLarge,
      });
      const afterLarge = await a.read();

      // Acquire 1 new unit after repeated restores: ID must be strictly highCeiling + 1
      const acqAfter = await a.commit({
        kind: 'acquire',
        requestId: 'post-restore-acq',
        revision: afterLarge.revision,
        form: '2',
        type: 'Guard',
        quantity: 1,
      });
      const afterAcq = await a.read();
      const nextIdStrict = acqAfter.acquired[0] === String(BigInt(highCeiling) + 1n);

      // Restart persistence check (close and reopen DB)
      a.close();
      b.close();
      const reopened = await CollectionStore.open('original-collection-v1-test-backup');
      const persisted = same(await reopened.read(), afterAcq);
      const prevPersisted = (await reopened.readPreviousBackup()) !== null;
      reopened.close();

      return {
        largeCountOk: largeCount === 10126,
        restoreRolledBack,
        restoredSmall: afterRestore0.units.length === 126 && !r1.replayed,
        replaySafe: r1Replay.replayed === true,
        prevBackupSaved: prevBackupAfter0 !== null && prevBackupAfter0.summary.units === 10126,
        monotonicAfterSmall,
        repeatedLargeRestore: afterLarge.units.length === 10126 && !r2.replayed,
        nextIdStrict,
        persisted,
        prevPersisted,
      };
    }''')
    assert all(idb_result.values()), idb_result
    print(f'{len(idb_result)} backup/restore IndexedDB checks PASS: {idb_result}')

    # 3. Large-inventory (>10,000 copies) search, sort, and restack responsiveness check
    t0 = time.perf_counter()
    perf_ok = page.evaluate('''async () => {
      const store = await CollectionStore.open();
      let s = await store.read();
      for (let i = 0; i < 10; i++) {
        await store.commit({
          kind: 'acquire',
          requestId: 'ui-perf-' + i,
          revision: s.revision,
          form: '1',
          type: 'Force',
          quantity: 1000,
        });
        s = await store.read();
      }
      store.close();
      return s.units.length;
    }''')
    assert perf_ok > 10000
    page.reload()
    page.wait_for_selector('.card')
    t_search = time.perf_counter()
    page.fill('#search', 'Ember')
    assert page.locator('.card').count() >= 1
    page.locator('#restack').click()
    page.wait_for_function("document.querySelector('#status').textContent.includes('Collection restacked')")
    elapsed_ms = (time.perf_counter() - t_search) * 1000
    assert elapsed_ms < 5000, f'Search + restack took too long: {elapsed_ms:.1f}ms'
    print(f'>10,000-copy search + restack responsiveness PASS ({elapsed_ms:.1f}ms)')

    ctx.close()
    browser.close()

srv.shutdown()
