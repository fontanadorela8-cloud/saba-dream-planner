"""Verify the actual PNG and PDF downloads, not a grid of templates."""
import fitz
from PIL import Image
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    page.goto('http://127.0.0.1:18721/saba-dream-planner/')
    page.set_default_timeout(12000)
    names=set()
    for i in range(16):
        page.select_option('#template',str(i))
        page.fill('#content',f'第{i+1}款手帳')
        for kind in ['png','pdf']:
            with page.expect_download() as result:
                page.click('#'+kind)
                if not names:page.click('#continue')
            dl=result.value
            assert f'01--P{i+1:02}-' in dl.suggested_filename
            names.add(dl.suggested_filename)
            if kind=='png':
                with Image.open(dl.path()) as im:
                    assert im.size==(2480,3508)
                    im.verify()
            else:
                with fitz.open(dl.path(),filetype='pdf') as doc:
                    assert len(doc)==1 and not doc.is_repaired
                    assert abs(doc[0].rect.width-595.276)<.1 and abs(doc[0].rect.height-841.89)<.1
                    images=doc[0].get_image_info()
                    assert len(images)==1 and (images[0]['width'],images[0]['height'])==(2480,3508)
            dl.delete()
    assert len(names)==32
    print('16 individual layouts × PNG/PDF: 32 distinct single-page downloads passed')
