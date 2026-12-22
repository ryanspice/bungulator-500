"""Check the marketing site, guide, FAQ and bundled demo as static files in Edge."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'website'

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='msedge')
    errors = []
    for rel in ['index.html', 'guide.html', 'faq.html', 'demo/index.html']:
        page = b.new_page(viewport=dict(width=1280, height=900))
        page.on('pageerror', lambda e: errors.append((rel, str(e))))
        page.goto((SITE / rel).resolve().as_uri())
        page.wait_for_timeout(250)
        # every internal link and image must resolve to a real file
        missing = page.evaluate("""() => {
          const out = []
          for (const a of document.querySelectorAll('a[href]')) {
            const h = a.getAttribute('href')
            if (h.startsWith('#') || h.startsWith('http')) continue
            out.push(h.split('#')[0])
          }
          for (const i of document.querySelectorAll('img')) out.push(i.getAttribute('src'))
          return [...new Set(out)].filter(h => h)
        }""")
        for href in missing:
            assert (SITE / href).exists(), (rel, href)
        imgs = page.evaluate("() => [...document.images].map(i => [i.getAttribute('src'), i.complete && i.naturalWidth > 0])")
        assert all(ok for _, ok in imgs), (rel, imgs)
        # no horizontal overflow at desktop or phone widths
        for w, h in [(1280, 900), (390, 844)]:
            page.set_viewport_size(dict(width=w, height=h))
            page.wait_for_timeout(100)
            over = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            assert over <= 2, (rel, w, over)
        if rel == 'faq.html':
            count = page.locator('details.faq').count()
            assert count >= 15, count
            page.locator('details.faq').nth(1).locator('summary').click()
            assert page.locator('details.faq').nth(1).get_attribute('open') is not None
        if rel == 'guide.html':
            assert page.locator('table.ref').count() >= 4
            assert page.locator('#quick-start').count() == 1
        if rel == 'index.html':
            assert page.locator('.card').count() >= 9
        if rel == 'demo/index.html':
            page.set_viewport_size(dict(width=1280, height=900))
            page.evaluate('reset()')
            page.click('#go')
            page.evaluate('start-=82000')
            page.wait_for_selector('#claim', timeout=3000)
            assert 'WINNER' in page.inner_text('#statusLine')
        page.close()
    assert not errors, errors
    b.close()
    print('PASS marketing site pages, FAQ, guide, bundled demo, links, images and mobile overflow')
