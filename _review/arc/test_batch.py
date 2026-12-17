"""Disposable pipeline fixtures. Never uses a model or production output."""
import tempfile
import threading
from functools import partial
import fitz
from playwright.sync_api import sync_playwright
from batch import SIZE, Image, Path, jobs, assemble, process, inspect_image, Reject
from engine import prompt_for, detection_valid, select_arc
from serve import ThreadingHTTPServer, Preview

class Fixture:
    calls=0
    def generate(self,prompt,seed):
        self.calls+=1
        return Image.linear_gradient('L').resize(SIZE).point(lambda n: 30+n*.65).convert('RGB')
    def detect(self,image):
        return self.calls==2,[1,int(self.calls==2)]

def check_browser(site):
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Preview,directory=str(site))) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        page=browser.new_page()
        page.set_default_timeout(10000)
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        page.wait_for_function('preview?.naturalWidth===1240')
        assert '自動初篩' in page.inner_text('#proof')
        page.fill('#content','測試年度願景')
        for fmt in ['png','pdf']:
            with page.expect_download() as dl:
                page.click('#'+fmt)
                if fmt=='png': page.click('#continue')
            path=dl.value.path()
            if fmt=='png':
                with Image.open(path) as im:
                    assert im.size==SIZE and im.getpixel((4,4))[0]<45
            else:
                with fitz.open(path,filetype='pdf') as doc:
                    assert len(doc)==1 and abs(doc[0].rect.width-595.276)<.1
                    assert doc[0].get_pixmap().pixel(1,1)[0]<45
        page.select_option('#template','1')
        page.wait_for_function("currentPair()==='01--P02' && !preview")
        browser.close()
        server.shutdown()

rows=jobs()
assert len(set(prompt_for(row[-1]) for row in rows))==384
assert select_arc(['Intel HD','Intel(R) Arc(TM)'])==1
assert not detection_valid([[0,0,100,100]],[[1,1,99,99]])
assert detection_valid([[0,0,100,100]],[[120,0,200,80]])
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp)
    site=work/'site'
    inventory=assemble(site)
    for size in [(200,300),SIZE]:
        try: inspect_image(Image.new('RGB',size,'white'),inventory)
        except Reject: pass
        else: raise AssertionError('blank accepted')
    engine=Fixture()
    assert process(engine,rows[:2],work,inventory,2)==1
    assert len(list((work/'rejected').glob('*.png')))==3
    assert (work/'accepted'/rows[0][3]).exists()
    assert assemble(site)==inventory and list(inventory['art'])==['01--P01']
    assert process(engine,rows[1:2],work,inventory,2)==0 and engine.calls==4
    check_browser(site)
    print('PASS: 384 jobs, rejects, retry, restart, local preview and A4 PNG/PDF fixture')
