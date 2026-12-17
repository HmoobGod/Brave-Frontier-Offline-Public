from pathlib import Path
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser_path = os.environ.get('CHROMIUM_PATH')
    browser = p.chromium.launch(**({'executable_path': browser_path} if browser_path else {}))
    for width in [320, 393, 800]:
        page = browser.new_page(viewport={'width':width,'height':852})
        errors=[]
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto((Path(__file__).parent / 'preview.html').as_uri())
        assert page.locator('.status').inner_text().endswith('∞')
        assert page.locator('.card').count()==5
        page.locator('#search').fill('Sturdy')
        assert page.locator('.card').count()==1
        page.locator('#search').fill('')
        card=page.get_by_role('button',name='Nova, Swift, 5 copies',exact=True)
        assert card.locator('.count').inner_text()=='×5'
        assert card.locator('.typing').inner_text()=='Swift'
        assert card.locator('.typing').bounding_box()['y']>=card.locator('.portrait').bounding_box()['y']+card.locator('.portrait').bounding_box()['height']-1
        card.click()
        assert page.get_by_role('checkbox',name='Select copy 1',exact=True).is_disabled()
        assert page.get_by_role('checkbox',name='Select copy 4',exact=True).is_disabled()
        page.locator('#quantity').fill('2')
        page.locator('#add').click()
        assert page.locator('#preview').inner_text().startswith('2/5')
        assert page.get_by_role('checkbox',name='Select copy 5',exact=True).is_checked()==False
        page.get_by_role('button',name='Review selection').click()
        assert 'Exact copy IDs: 2, 3' in page.locator('#review').inner_text()
        page.get_by_role('button',name='Confirm review',exact=True).click()
        assert 'Reviewed exact IDs 2, 3' in page.locator('#message').inner_text()
        page.get_by_role('checkbox',name='Select copy 5',exact=True).check()
        page.get_by_role('button',name='Review selection').click()
        review=page.get_by_role('button',name='Confirm review',exact=True)
        assert review.is_disabled()
        page.locator('#investment-ack').check()
        assert review.is_enabled()
        review.click()
        assert 'No units consumed' in page.locator('#message').inner_text()
        page.get_by_role('button',name='Remove copy 5').click()
        page.get_by_role('button',name='Remove copy 2').click()
        assert page.locator('#preview').inner_text().startswith('1/5')
        page.locator('#target').select_option('6')
        assert page.locator('#preview').inner_text().startswith('0/5')
        page.locator('#group').click()
        assert page.locator('.card').count()==14
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        assert not errors, errors
        page.close()
    browser.close()
print('3 viewport interaction suites PASS')
