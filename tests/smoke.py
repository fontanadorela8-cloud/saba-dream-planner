from playwright.sync_api import sync_playwright
from PIL import Image
import fitz
import os

def check_pdf(data):
    with fitz.open(stream=data,filetype='pdf') as doc:
        assert len(doc)==1 and not doc.is_repaired
        page=doc[0]
        assert abs(page.rect.width-595.28)<1 and abs(page.rect.height-841.89)<1
        rect=page.get_image_info()[0]['bbox']
        assert rect[0]>=-.1 and rect[1]>=-.1 and rect[2]<=596 and rect[3]<=842
        assert min(page.get_pixmap().samples)<150

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    for width in [390,1366]:
        page=browser.new_page(viewport={'width':width,'height':850},is_mobile=width<500,has_touch=width<500)
        errors=[]
        page.on('pageerror',lambda error: errors.append(str(error)))
        page.on('response',lambda r: errors.append(r.url) if r.status>=400 else None)
        page.goto('http://localhost:8091/saba-dream-planner/')
        assert page.evaluate('document.body.scrollWidth<=innerWidth')
        assert page.locator('#gallery button').count()==24
        if width<500:
            page.tap('#menu')
            page.tap('nav a[href="#studio"]')
            assert not page.is_visible('nav')
        page.click('#gallery button:nth-of-type(2)')
        page.fill('#content','願景測試')
        page.click('#add button')
        page.fill('#content','我的夢想')
        page.reload()
        assert page.evaluate("state.items.at(-1).content")=='我的夢想'
        assert page.input_value('#content')=='願景測試'
        for kind in ['png','pdf']:
            with page.expect_download() as download:
                page.click('#'+kind)
                if kind=='png': page.click('#continue')
            file=download.value.path()
            if kind=='png':
                im=Image.open(file)
                assert im.size==(2480,3508) and im.crop((210,360,800,580)).getextrema()[0][0]<130
            else:
                check_pdf(file.read_bytes())
        page.evaluate('window.print=()=>window.printed=true')
        page.click('#print')
        page.wait_for_function('window.printed')
        check_pdf(page.pdf(prefer_css_page_size=True))
        assert not errors,errors
        print(width,'passed')
