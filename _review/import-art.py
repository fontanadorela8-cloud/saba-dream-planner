"""Validate source PNGs, then package static WebP assets. No network access."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
styles = json.loads((ROOT/'palettes.js').read_text().split('=',1)[1].strip(' ;\n'))
parser = argparse.ArgumentParser()
parser.add_argument('source',type=Path)
parser.add_argument('--check',action='store_true')
args = parser.parse_args()
source = args.source.resolve(strict=True)
if not source.is_dir():
    parser.error('需要素材目錄')
pairs = {}
font = source/'F04.woff2'
allowed = {f'{code}{suffix}.png' for code in styles for suffix in ('','-decor')}
for path in source.iterdir():
    if path.name.startswith('.') or path == font:
        continue
    if path.name not in allowed:
        parser.error(f'未識別的素材 {path.name}')
    code = path.name.split('.')[0].split('-')[0]
    pairs[code] = (source/f'{code}.png',source/f'{code}-decor.png')
if not pairs and not font.exists():
    parser.error('沒有可匯入的檔案')

def identify(path):
    return subprocess.check_output(['identify','-format','%m %wx%h %[opaque]',path],text=True).lower()

for code,(bg,decor) in pairs.items():
    for file,spec in [(bg,'png 2480x3508 true'),(decor,'png 1600x1600 false')]:
        if not file.is_file() or identify(file)!=spec:
            parser.error(f'{file.name} 缺件或規格不符，要求 {spec}')
    if float(subprocess.check_output(['convert',decor,'-alpha','extract','-format','%[fx:mean]','info:']))<0.001:
        parser.error(f'{decor.name} 為空白圖')
if font.exists() and font.read_bytes()[:4]!=b'wOF2':
    parser.error('F04 字型格式錯誤')
inventory = json.loads((ROOT/'inventory.js').read_text().split('=',1)[1].strip(' ;\n'))
inventory['styles']=sorted(set(inventory['styles'])|set(pairs))
inventory['font']=font.exists() or inventory['font']
print('規格檢查通過', inventory)
if args.check:
    raise SystemExit()
with tempfile.TemporaryDirectory() as temp:
    out=Path(temp)
    for code,(bg,decor) in pairs.items():
        for src,folder,suffix,width,quality in [
            (bg,'original','',2480,97),(bg,'preview','',1240,91),
            (bg,'thumb','',240,84),(decor,'decor','',1600,96),
            (decor,'decor','-preview',480,91)]:
            dest=out/folder/f'{code}{suffix}.webp'
            dest.parent.mkdir(exist_ok=True)
            subprocess.run(['convert',src,'-colorspace','sRGB','-resize',str(width)+'x',
                            '-strip','-quality',str(quality),dest],check=True)
    if font.exists():
        (out/'fonts').mkdir()
        shutil.copyfile(font,out/'fonts/F04.woff2')
    for path in out.glob('*/*'):
        dest=ROOT/'assets'/path.relative_to(out)
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(path,dest)
    (ROOT/'inventory.js').write_text('const inventory = '+json.dumps(inventory)+';\n')
