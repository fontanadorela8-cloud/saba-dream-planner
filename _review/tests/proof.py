import base64
from pathlib import Path
import sys
import fitz
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
url='http://127.0.0.1:18721/saba-dream-planner/'
def difference(a,b):
    return round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3,3)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width in [1366,390]:
        p=browser.new_page(viewport={'width':width,'height':1200 if width>500 else 844},
                           is_mobile=width<500,has_touch=width<500)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.on('response',lambda r: errors.append(r.url) if r.status>=400 else None)
        p.goto(url)
        p.wait_for_function('preview?.bg && preview.decor && $("avatar").naturalWidth')
        p.evaluate('select(null)')
        p.locator('canvas').screenshot(path=out/f'preview-{width}.png')
        p.locator('#studio').screenshot(path=out/f'editor-{width}.png')
        (out/'canvas.png').write_bytes(base64.b64decode(p.evaluate('canvas.toDataURL().split(",")[1]')))
        for kind in ['png','pdf']:
            with p.expect_download() as dl:
                p.click('#'+kind)
                if kind=='png':
                    p.click('#continue')
            dl.value.save_as(out/f'garden-{width}.{kind}')
        png=Image.open(out/f'garden-{width}.png').convert('RGB')
        assert png.size==(2480,3508)
        with fitz.open(out/f'garden-{width}.pdf') as doc:
            assert len(doc)==1 and abs(doc[0].rect.height-841.89)<.1
            pix=doc[0].get_pixmap(matrix=fitz.Matrix(1240/doc[0].rect.width,1754/doc[0].rect.height))
            pdf=Image.frombytes('RGB',(pix.width,pix.height),pix.samples).resize((1240,1754))
            if width==1366: pix.save(str(out/'pdf-render.png'))
        a=Image.open(out/'canvas.png').convert('RGB')
        b=png.resize(a.size)
        for region in [(0,0,1240,1754),(0,0,1240,390),(0,1420,1240,1754)]:
            crop=b.crop(region)
            scores=[difference(x.crop(region),crop) for x in [a,pdf]]
            print(width, region, scores,flush=True)
            assert max(scores)<12 and min(ImageStat.Stat(crop).stddev)>20
        p.select_option('#layers','1')
        before=p.evaluate("canvas.getContext('2d').getImageData(900,90,1,1).data.join()")
        p.fill('#content','光之花園')
        assert p.evaluate("canvas.getContext('2d').getImageData(900,90,1,1).data.join()")==before
        p.click('#stickers button:nth-child(2)')
        p.wait_for_function('selected?.type==="sticker"')
        p.evaluate('select(null)')
        digest='''async ()=> {
          const data=canvas.getContext('2d').getImageData(0,0,1240,1754).data;
          return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data))).join();
        }'''
        baseline=p.evaluate(digest)
        switches=p.locator('#planes input')
        assert switches.count()==6
        for switch in switches.all():
            switch.uncheck()
            assert p.evaluate(digest)!=baseline
            switch.check()
            assert p.evaluate(digest)==baseline
        assert not errors,errors
        p.close()
