"""Stage only complete, explicitly identified artwork. The import does not approve art."""
import argparse,json,re,shutil,subprocess,tempfile
from pathlib import Path

root=Path(__file__).resolve().parent
def catalog(name):
    return json.loads((root/(name+'.js')).read_text().split('=',1)[1].strip(' ;\n'))

parser=argparse.ArgumentParser()
parser.add_argument('source',type=Path)
parser.add_argument('--check',action='store_true')
args=parser.parse_args()
styles=catalog('palettes')
stories={s['id'] for s in catalog('stories')}
inventory=catalog('inventory')
pending={}
extras={}
def inspect(path):
    return subprocess.check_output(['identify','-format','%m %wx%h %[opaque]',path],text=True).lower()

for path in sorted(args.source.iterdir()):
    if path.name.startswith('.'):
        continue
    if path.name=='F04.woff2':
        if path.read_bytes()[:4]!=b'wOF2':
            parser.error('F04 檔頭不符')
        extras['fonts/F04.woff2']=path
        inventory['font']=True
        continue
    if path.name=='logo.png':
        if inspect(path)!='png 1200x480 false':
            parser.error('Logo 須為透明 1200 × 480 PNG')
        alpha=float(subprocess.check_output(['convert',path,'-alpha','extract','-format','%[fx:mean]','info:']))
        if alpha<.001:parser.error('Logo 全透明')
        extras['brand/logo.png']=path
        inventory['logo']=True
        continue
    match=re.fullmatch(r'([A-Z0-9]+)--([a-z0-9-]+)--(mackerel|leopard|both)\.png',path.name)
    if not match or match[1] not in styles or match[2] not in stories:
        parser.error('請檢查畫風、故事及原畫動物標記 '+path.name)
    pair=match[1]+'--'+match[2]
    if pair in pending:parser.error('同一配對重複 '+pair)
    if inspect(path)!='png 2480x3508 true':parser.error('原圖須為不透明 2480 × 3508 PNG')
    pending[pair]=path
    inventory['art'][pair]=match[3]
if not pending and not extras:parser.error('未提供素材')
print('檔案規格檢查通過，動物、畫質及授權仍須人工確認',list(pending),list(extras))
if args.check:raise SystemExit()
with tempfile.TemporaryDirectory() as tmp:
    stage=Path(tmp)
    for pair,path in pending.items():
        for folder,width,quality in [('original',2480,97),('preview',1240,92),('thumb',240,82)]:
            dest=stage/folder/(pair+'.webp')
            dest.parent.mkdir(exist_ok=True)
            subprocess.run(['convert',path,'-colorspace','sRGB','-resize',str(width)+'x','-strip','-quality',str(quality),dest],check=True)
    for name,src in extras.items():
        (stage/name).parent.mkdir(exist_ok=True)
        shutil.copyfile(src,stage/name)
    for src in stage.glob('*/*'):
        dest=root/'assets'/src.relative_to(stage)
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(src,dest)
    (root/'inventory.js').write_text('const inventory = '+json.dumps(inventory)+';\n')
