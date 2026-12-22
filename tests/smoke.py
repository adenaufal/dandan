"""Uji asap di Chromium: python tests/smoke.py
Perlu: pip install playwright && playwright install chromium"""
import functools
import http.server
import pathlib
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
failed = []


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def ok(name, cond, info=''):
    print('OK  ' if cond else 'FAIL', name, info)
    if not cond:
        failed.append(name)


def start(p, url, w, h, touch=False):
    browser = p.chromium.launch()
    page = browser.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch).new_page()
    page.errs = []
    page.on('pageerror', lambda e: page.errs.append(str(e)))
    page.on('requestfailed', lambda r: page.errs.append('gagal ' + r.url))
    page.on('response', lambda r: page.errs.append(f'{r.status} {r.url}') if r.status >= 400 and 'favicon' not in r.url else None)
    page.goto(url)
    page.wait_for_selector('#go:not([disabled])', timeout=40000)
    page.click('#go')
    page.wait_for_selector('#dlg[open]', timeout=5000)
    page.click('#dlgX')
    page.wait_for_timeout(400)
    return browser, page


def desktop(p, url):
    browser, page = start(p, url, 1366, 768)
    n = page.evaluate('ITEMS.length')
    worn = page.evaluate("""async () => {
        const bad = [];
        for (const i of ITEMS) for (const v of i.v) {
            if (DANDAN.S.wear[i.slot]?.id === i.id && DANDAN.S.wear[i.slot].v === v.k) continue;
            DANDAN.wear(i.id, v.k);
            await new Promise(r => setTimeout(r, 15));
            if (i.id !== 'a_belt' && DANDAN.S.wear[i.slot]?.id !== i.id) bad.push(i.id + ':' + v.k);
        }
        return bad;
    }""")
    ok(f'{n} barang bisa dipakai', n == 57 and not worn, worn)
    bare = page.evaluate("""() => {
        let bad = 0;
        for (let i = 0; i < 200; i++) {
            document.querySelector('#tr-shuffle').click();
            const w = DANDAN.S.wear;
            if (!w.dress && !(w.top && w.bottom)) bad++;
        }
        return bad;
    }""")
    ok('200 acakan selalu berpakaian lengkap', bare == 0, bare)
    page.evaluate('DANDAN.take(BRIEFS[0].id)')
    page.click('#orb')
    page.wait_for_selector('#dlg[open] .score', timeout=8000)
    ok('teman memberi nilai', True)
    page.click('#dlgX')
    page.wait_for_timeout(500)
    page.keyboard.press('p')
    page.wait_for_selector('#booth[open]')
    page.wait_for_timeout(800)
    page.click('#boothSave')
    link = page.locator('#dlgB a.btn', has_text='Simpan PNG')
    link.wait_for(timeout=8000)
    with page.expect_download(timeout=8000) as d:
        link.click()
    png = pathlib.Path(d.value.path()).read_bytes()
    size = int.from_bytes(png[16:20], 'big'), int.from_bytes(png[20:24], 'big')
    ok('foto stiker tersimpan', png[:4] == b'\x89PNG' and size == (720, 960), size)
    ok('tanpa galat di desktop', not page.errs, page.errs[:3])
    browser.close()


def phone(p, url):
    browser, page = start(p, url, 390, 844, touch=True)
    ok('ponsel tanpa geser samping', page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    page.locator('.tile').nth(1).tap()
    page.wait_for_timeout(300)
    ok('tanpa galat di ponsel', not page.errs, page.errs[:3])
    browser.close()


server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p:
    url = f'http://127.0.0.1:{server.server_port}/'
    desktop(p, url)
    phone(p, url)
server.shutdown()
sys.exit(bool(failed))
