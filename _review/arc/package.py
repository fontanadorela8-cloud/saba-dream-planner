"""Package the review app without any generated files or user data."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sys
root=Path(__file__).resolve().parents[2]
with ZipFile(sys.argv[1],'w',ZIP_DEFLATED) as z:
    for name in ('style.css','assets/demo/characters.webp'):
        z.write(root/name,name)
    for name in ('index.html','catalog.js','app.js','artwork.js','inventory.js','palettes.js','ASSETS.csv',
                 'arc/requirements.txt','arc/engine.py','arc/batch.py','arc/serve.py'):
        z.write(root/'_review'/name,'_review/'+name)
    arc=root/'_review/arc'
    z.writestr('README.txt',b'\xef\xbb\xbf'+(arc/'README.md').read_bytes())
    for name in ('Start.cmd','Preview.cmd'):
        script=(arc/name.lower()).read_text().replace('\n','\r\n')
        z.writestr('_review/arc/'+name.lower(),script)
        z.writestr(name,'@echo off\r\ncall "%~dp0_review\\arc\\'+name.lower()+'" %*\r\n')
    for name,args in [('SpeedTest','--benchmark --model fast'),
                      ('CompareStandard','--benchmark --model standard'),
                      ('StartFast','--model fast')]:
        z.writestr(name+'.cmd','@echo off\r\ncall "%~dp0Start.cmd" '+args+' %*\r\n')
