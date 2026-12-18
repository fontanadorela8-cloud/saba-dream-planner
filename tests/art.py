from io import BytesIO
from PIL import Image
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    image=BytesIO()
    Image.new('RGB',(12,12),'red').save(image,'WEBP')
    paths=[]
    def respond(route):
        paths.append(route.request.url.split('/')[-2])
        route.fulfill(body=image.getvalue(),content_type='image/webp')
    page.route('**/02.webp',respond)
    page.route('**/app.js',lambda route: route.fulfill(body=route.fetch().text().replace('art: []',"art: ['02']"),content_type='text/javascript'))
    page.goto('http://localhost:8091/saba-dream-planner/')
    page.wait_for_function("document.querySelector('.swatch img:not(.sheet)').naturalWidth===12")
    assert paths==['thumb']
    page.click('#gallery button:nth-of-type(2)')
    page.wait_for_function("canvas.getContext('2d').getImageData(2,2,1,1).data[1]<100")
    assert paths==['thumb','preview']
    with page.expect_download() as download:
        page.click('#png')
        page.click("#continue")
    assert paths==['thumb','preview','original']
    assert Image.open(download.value.path()).getpixel((2,2))[1]<100
    print('art passed')
