"""Temporary synthetic pixels test the renderer, never the artwork quality."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import fitz

with tempfile.TemporaryDirectory() as folder:
    work=Path(folder)
    for name in ('import-art.py','catalog.js'):
        shutil.copy(Path(__file__).resolve().parents[1]/name,work/name)
    (work/'inventory.js').write_text('const inventory = {"art":{},"logo":false,"font":false};')
    source=work/'input'
    source.mkdir()
    def run(ok,reason=None):
        p=subprocess.run([sys.executable,work/'import-art.py',source],capture_output=True)
        assert (p.returncode==0)==ok,p.stderr
        if reason:assert reason in p.stderr.decode(),p.stderr
    def solid(name,color,size='2480x3508'):
        subprocess.run(['convert','-size',size,'xc:'+color,source/name],check=True)
    solid('01--P01--mackerel.png','red','16x16')
    run(False)
    (source/'01--P01--mackerel.png').rename(source/'01--P01--both.png')
    run(False)
    first=source/'01--P01--both.png'
    second=source/'01--P02--both.png'
    subprocess.run(['convert','-size','2480x3508','radial-gradient:white-black','-roll','+410+0',first],check=True)
    subprocess.run(['convert',first,'-flop','-level','4%,98%',second],check=True)
    run(False,'構圖指紋')
    solid('01--P01--both.png','#aa2244')
    shutil.copy(source/'01--P01--both.png',source/'01--P02--both.png')
    run(False)
    solid('01--P02--both.png','#2266aa')
    solid('02--P02--both.png','#44aa22')
    subprocess.run(['convert','-size','1200x480','xc:none','-fill','black','-draw','rectangle 30,30 1170,450',source/'logo.png'],check=True)
    run(True)
    assert (source/'logo.png').read_bytes()==(work/'assets/brand/logo.png').read_bytes()
    shutil.copy(source/'01--P01--both.png',source/'03--P09--both.png')
    run(False)
    assert len(list((work/'assets').glob('*/*.webp')))==9
    with sync_playwright() as pw:
        p=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']).new_page()
        paths=[]
        def serve(route):
            rel=route.request.url.split('/saba-dream-planner/')[-1]
            if rel=='inventory.js' or rel.startswith('assets/'):
                paths.append(rel)
                route.fulfill(path=work/rel)
            else: route.continue_()
        p.route('**/*',serve)
        p.goto('http://127.0.0.1:18721/saba-dream-planner/')
        p.wait_for_function('brandLogo && preview?.naturalWidth===1240')
        assert not any('original' in s for s in paths)
        for i,n,channel in [(0,0,0),(0,1,2),(1,1,1)]:
            p.select_option('#template',str(n))
            p.select_option('#styleChoice',str(i))
            p.wait_for_function('preview && preview.src.includes(currentPair())')
            assert p.evaluate('''ch=>[[0,0],[1239,0],[0,1753],[1239,1753]].every(([x,y])=>
                canvas.getContext('2d').getImageData(x,y,1,1).data[ch]>160)''',channel)
        p.evaluate('select(null)')
        digest='''async ()=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',
            canvas.getContext('2d').getImageData(0,0,1240,1754).data))).join()'''
        baseline=p.evaluate(digest)
        for switch in p.locator('#planes input').all():
            switch.uncheck()
            assert p.evaluate(digest)!=baseline
            switch.check()
            assert p.evaluate(digest)==baseline
        for kind in ['png','pdf']:
            with p.expect_download() as dl:
                p.click('#'+kind)
                if kind=='png':p.click('#continue')
            assert '02--P02' in dl.value.suggested_filename
            if kind=='png': im=Image.open(dl.value.path()).convert('RGB')
            else:
                with fitz.open(dl.value.path(),filetype='pdf') as doc:
                    pix=doc[0].get_pixmap()
                    im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
            for x,y in [(.01,.01),(.99,.01),(.01,.99),(.99,.99),(.5,.9)]:
                assert im.getpixel((int(x*im.width),int(y*im.height)))[1]>150
            assert max(im.getpixel((int(.88*im.width),int(.95*im.height))))<40
        assert 'assets/original/02--P02.webp' in paths
        print('Pair selection, four layer toggles, corner and logo pixels in PNG + PDF passed')
