"""Download every separate layout through the browser. No artwork approval is implied."""
import asyncio, csv, json, sys
from pathlib import Path
from playwright.async_api import async_playwright
from PIL import Image
import fitz

base=Path(__file__).resolve().parents[1]
catalog=json.loads((base/'catalog.js').read_text().split('=',1)[1].strip(' ;\n'))
pairs=[(i,j,f'{style[0]}--P{j+1:02}') for i,style in enumerate(catalog['styles'])
       for j in range(len(catalog['templates']))]
assert len(set(p for _,_,p in pairs))==384

def validate(path,kind):
    if kind=='png':
        with Image.open(path) as im:
            assert im.size==(2480,3508) and im.format=='PNG'
            im.verify()
    else:
        with fitz.open(path,filetype='pdf') as doc:
            assert len(doc)==1 and not doc.is_repaired
            assert abs(doc[0].rect.width-595.276)<.1 and abs(doc[0].rect.height-841.89)<.1
            images=doc[0].get_image_info()
            assert len(images)==1 and (images[0]['width'],images[0]['height'])==(2480,3508)

async def main():
    results={}
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        async def run(batch):
            page=await browser.new_page()
            page.set_default_timeout(60000)
            await page.goto('http://127.0.0.1:18723/saba-dream-planner/')
            first=True
            for i,j,pair in batch:
                actual=await page.evaluate("""async ([i,j])=>{
                    template.value=j;
                    await choose(i);
                    return currentPair();
                }""",[i,j])
                assert actual==pair
                for kind in ('png','pdf'):
                    try:
                        async with page.expect_download(timeout=18000) as event:
                            await page.locator('#'+kind).click(force=True)
                            if first:
                                await page.locator('#continue').click(force=True)
                                first=False
                        dl=await event.value
                    except Exception:
                        print('Download failed',pair,kind,await page.locator('#status').inner_text(),flush=True)
                        raise
                    name=dl.suggested_filename
                    assert pair in name and name.endswith('.'+kind) and name not in results
                    path=await dl.path()
                    validate(path,kind)
                    results[name]=(pair,kind,name,'2480 × 3508','通過')
                    await dl.delete()
                    if len(results)%64==0:print(len(results),flush=True)
            await page.close()
        await asyncio.gather(*(run(pairs[i::4]) for i in range(4)))
        await browser.close()
    assert len(results)==768
    with Path(sys.argv[1]).open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['配對','格式','單張檔名','影像尺寸','版型測試（未含正式原圖）'])
        w.writerows(results[k] for k in sorted(results))
asyncio.run(main())
