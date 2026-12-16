from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width in [1366,390]:
        page=browser.new_page(viewport={'width':width,'height':1350 if width>500 else 844},is_mobile=width<500,has_touch=width<500)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
        page.goto('http://127.0.0.1:18721/saba-dream-planner/planner.html')
        assert page.locator('#planes input').count()==4
        assert page.locator('.social a[target="_blank"]').count()==9
        assert page.input_value('#opacity')=='100'
        page.select_option('#layers','1')
        page.fill('#content','小晴')
        page.evaluate('select(null)')
        page.locator('#studio').screenshot(path=out/f'editor-{width}.png')
        page.locator('canvas').screenshot(path=out/f'layout-{width}.png')
        for kind in ['png','pdf']:
            with page.expect_download() as dl:
                page.click('#'+kind)
                if kind=='png':page.click('#continue')
            assert '01--P01' in dl.value.suggested_filename
            dl.value.save_as(out/f'review-{width}.{kind}')
        if page.evaluate("!!draftURL('01--P02')"):
            page.select_option('#template','1')
            page.wait_for_function('preview && preview.src===draftURL(currentPair())')
            page.select_option('#layers','1')
            page.fill('#content','小晴')
            page.evaluate('select(null)')
            page.locator('canvas').screenshot(path=out/f'goals-{width}.png')
            for kind in ['png','pdf']:
                with page.expect_download() as dl:
                    page.click('#'+kind)
                assert '01--P02' in dl.value.suggested_filename
                dl.value.save_as(out/f'goals-review-{width}.{kind}')
        if width>500:
            seen=page.evaluate('''async()=>{
                const pairs=new Set();
                for(let i=0;i<styles.length;i++){
                    await choose(i);
                    for(let n=0;n<templates.length;n++){
                        template.value=n;
                        await openPage();
                        const pair=currentPair();
                        if(!state.items.length || !inventory.art[pair] && !draftURL(pair) && preview)throw Error('wrong art');
                        pairs.add(pair);
                    }
                }
                return pairs.size;
            }''')
            assert seen==384,seen
        page.select_option('#styleChoice','23')
        page.select_option('#template','0')
        assert page.evaluate('state.items[1].content')=='你的名字'
        page.select_option('#layers','1')
        page.fill('#content','小雨')
        page.select_option('#template','1')
        assert page.evaluate('state.items[1].content')=='你的名字'
        page.select_option('#template','0')
        page.reload()
        assert page.evaluate('currentPair()')=='M08--P01'
        assert page.evaluate('state.items[1].content')=='小雨'
        page.select_option('#styleChoice','0')
        assert page.evaluate('state.items[1].content')=='小晴'
        page.click('#stickers button:nth-child(2)')
        page.wait_for_function('selected?.type==="sticker"')
        page.click('#remove')
        with page.expect_download() as dl: page.click('#pdf')
        assert dl.value.suggested_filename.endswith('.pdf')
        assert not errors,errors
        print('Portable preview, rename, draft, reminder and PDF passed',width)
        page.close()
