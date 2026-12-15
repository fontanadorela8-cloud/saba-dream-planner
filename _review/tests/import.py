"""Test batch validation and rendering without registering test images in the checkout."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import json
import sys
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
with TemporaryDirectory() as tmp:
    work=Path(tmp)
    for name in ('inventory.js','import-art.py','palettes.js'):
        shutil.copy(root/name,work/name)
    (work/'inventory.js').write_text('const inventory = {"styles":[],"font":false};')
    source=work/'input'
    source.mkdir()
    def convert(*args):
        subprocess.run(['convert',*args],check=True)
    def run(ok):
        result=subprocess.run([sys.executable,work/'import-art.py',source],capture_output=True)
        assert (result.returncode==0)==ok,result.stderr
    convert('-size','2480x3508','xc:#7d3946',source/'01.png')
    run(False)
    convert('-size','1600x1600','xc:none','-fill','gold','-draw','circle 800,800 800,460',source/'01-decor.png')
    convert('-size','100x100','xc:blue',source/'A01.png')
    shutil.copy(source/'01-decor.png',source/'A01-decor.png')
    run(False)
    assert not (work/'assets').exists()
    convert('-size','2480x3508','xc:blue',source/'A01.png')
    run(True)
    assert len(list((work/'assets').glob('*/*.webp')))==10
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        p=browser.new_page()
        paths=[]
        def serve(route):
            rel=route.request.url.split('/saba-dream-planner/')[-1]
            path=work/rel
            if path.is_file() and rel not in ['palettes.js','import-art.py']:
                paths.append(rel)
                route.fulfill(path=path)
            else:
                route.continue_()
        p.route('**/*',serve)
        p.goto('http://127.0.0.1:18721/saba-dream-planner/')
        p.wait_for_function('preview?.bg?.naturalWidth===1240')
        assert 'assets/preview/01.webp' in paths and 'assets/decor/01-preview.webp' in paths
        assert not any('original' in path for path in paths)
        assert p.evaluate('canvas.getContext("2d").getImageData(2,2,1,1).data[0]') in range(119,132)
        with p.expect_download() as event:
            p.click('#png')
            p.click('#continue')
        assert 'assets/original/01.webp' in paths and 'assets/decor/01.webp' in paths
        print('Batch import, missing/bad size rejection, preview and original loads passed')
