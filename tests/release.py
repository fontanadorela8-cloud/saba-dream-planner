from playwright.sync_api import sync_playwright
from PIL import Image
import fitz

urls=['https://www.facebook.com/profile.php?id=61595338683645',
      'https://www.tiktok.com/@yinyinshenji',
      'https://www.youtube.com/@%E9%AF%96%E9%AD%9ASaba%E8%AA%AA%E8%AA%AA']
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    errors=[]
    page.on('pageerror',lambda error: errors.append(str(error)))
    page.on('response',lambda r: errors.append(r.url) if r.status>=400 else None)
    page.goto('http://localhost:8091/saba-dream-planner/')
    assert page.locator('.social a').evaluate_all('els=>els.map(a=>a.target==="_blank" && a.href)')==urls*3
    assert page.input_value('#font')=='F04'
    assert page.locator('#gallery h3').count()==3
    page.locator('#gallery').screenshot(path='/tmp/halls.png')
    page.locator('canvas').screenshot(path='/tmp/page.png')
    assert page.evaluate('''async ()=>{
      const thumbs=document.querySelectorAll('.swatch img');
      await Promise.all([...thumbs].map(img=>img.decode()));
      return thumbs.length===24 && new Set(styles.map(s=>s[1])).size===24;
    }''')
    counts=page.evaluate('''async ()=>{
      const checks=[];
      for(let t=0;t<16;t++){
        template.selectedIndex=t;
        openPage();
        const signatures=new Set();
        for(let i=0;i<24;i++){
          await choose(i);
          if(!preview || !state.items.length) throw Error("empty");
          const data=canvas.getContext("2d").getImageData(660,130,100,100).data;
          let hash=0;
          for(let j=0;j<data.length;j+=4)hash=(hash*31+data[j])|0;
          signatures.add(hash);
        }
        checks.push(signatures.size);
      }
      return checks;
    }''')
    assert counts==[24]*16,counts
    page.select_option('#template','4')
    page.select_option('#layers',label='12 ・ 1')
    page.fill('#content','1 日')
    assert page.evaluate("selected.content")=='1 日'
    page.select_option('#layers','0')
    page.click('#remove')
    assert page.evaluate('state.art.hidden')
    page.click('#remove')
    for button in page.locator('#stickers button').all():
        button.click()
    page.wait_for_function('state.items.filter(o=>o.type==="sticker").length===4')
    page.click('#pdf')
    assert page.is_visible('dialog')
    with page.expect_download() as dl:
        page.click('#continue')
    with fitz.open(dl.value.path(),filetype='pdf') as pdf:
        assert len(pdf)==1 and not pdf.is_repaired
        pixels=pdf[0].get_pixmap(matrix=fitz.Matrix(2,2))
        printed=Image.frombytes('RGB',(pixels.width,pixels.height),pixels.samples)
        assert printed.crop((941,1585,982,1621)).getextrema()[0][0]<140
        assert printed.crop((995,1590,1088,1620)).getextrema()[0][0]<140
    page.reload()
    with page.expect_download() as dl:
        page.click('#png')
    image=Image.open(dl.value.path())
    assert image.crop((1960,3296,2048,3384)).getextrema()[0][0]<140
    assert image.crop((2072,3316,2264,3380)).getextrema()[0][0]<140
    assert not errors,errors
    print('384 combinations, links, stickers, layers, reminder, exported branding passed')
    mobile=browser.new_page(viewport={'width':375,'height':812},is_mobile=True,has_touch=True)
    mobile.goto('http://localhost:8091/saba-dream-planner/')
    mobile.tap('#gallery button:last-child')
    mobile.tap('#stickers button:nth-child(2)')
    mobile.wait_for_function('selected.type==="sticker"')
    mobile.locator('canvas').scroll_into_view_if_needed()
    box=mobile.locator('canvas').bounding_box()
    x=box['x']+box['width']*210/620
    y=box['y']+box['height']*225/877
    session=mobile.context.new_cdp_session(mobile)
    for action,points in [('touchStart',[dict(x=x,y=y)]),('touchMove',[dict(x=x+35,y=y+25)]),('touchEnd',[])]:
        # Space out touch events to model dragging instead of a high velocity fling.
        mobile.wait_for_timeout(150)
        session.send('Input.dispatchTouchEvent',dict(type=action,touchPoints=points))
    assert mobile.evaluate('selected.type==="sticker" && selected.x>200 && styleIndex===23')
    mobile.tap('#add button:nth-child(3)')
    mobile.fill('#cols','7')
    mobile.locator('#cols').blur()
    assert mobile.evaluate('selected.cols===7')
    mobile.tap('#png')
    mobile.tap('#cancel')
    with mobile.expect_download() as dl:
        mobile.tap('#pdf')
    assert dl.value.suggested_filename.endswith('.pdf')
    print('mobile touch drag, table and nonblocking reminder passed')
