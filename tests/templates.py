from playwright.sync_api import sync_playwright
import calendar

with sync_playwright() as pw:
    page=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']).new_page()
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://localhost:8091/saba-dream-planner/')
    for m in range(1,13):
        dates=page.evaluate('m=>calendar(2027,m)',m)
        weeks=calendar.Calendar(6).monthdayscalendar(2027,m)
        assert dates==[[d,c,r] for r,week in enumerate(weeks) for c,d in enumerate(week) if d]
    for n in range(16):
        page.select_option('#template',str(n))
        for i in range(3):
            page.select_option('#mode',index=i)
            count=page.evaluate('state.items.length')
            assert (count==0 if i==2 else count>=3)
            assert page.evaluate('''state.items.every(o=>{
                const [w,h]=measure(canvas.getContext('2d'),o);
                return o.x+w<=620 && o.y+h<=877;
            })'''),(n,i)
    page.select_option('#template','4')
    page.select_option('#mode',index=0)
    page.select_option('#month','2')
    assert page.evaluate('state.items.length')==40
    page.select_option('#template','0')
    page.click('#add button:nth-child(3)')
    page.locator('canvas').scroll_into_view_if_needed()
    box=page.locator('canvas').bounding_box()
    x=box['x']+box['width']*.3
    y=box['y']+box['height']*.45
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x+30,y+20)
    page.mouse.up()
    assert page.evaluate('selected.type==="table" && selected.x>170')
    page.click('#remove')
    assert page.evaluate('state.items.length')==10
    for width in [320,375,412,768,820,1024,1440]:
        page.set_viewport_size({'width':width,'height':850})
        assert page.evaluate('document.body.scrollWidth<=innerWidth'),width
    assert not errors,errors
    print('16 templates, 3 modes, 365 dates, drag/delete and responsive checks passed')
