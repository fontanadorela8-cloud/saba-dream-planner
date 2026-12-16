"""Stage only complete, explicitly identified artwork. The import does not approve art."""
import argparse,json,re,shutil,subprocess,tempfile,hashlib
from pathlib import Path

root=Path(__file__).resolve().parent
def catalog(name):
    return json.loads((root/(name+'.js')).read_text().split('=',1)[1].strip(' ;\n'))

parser=argparse.ArgumentParser()
parser.add_argument('source',type=Path)
parser.add_argument('--check',action='store_true')
args=parser.parse_args()
data=catalog('catalog')
pairs={f'{style[0]}--P{i:02}' for style in data['styles'] for i,_ in enumerate(data['templates'],1)}
if len(pairs)!=384:parser.error('目錄必須含 384 個獨立代碼')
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
        if not re.fullmatch(r'png [1-9]\d*x[1-9]\d* (true|false)',inspect(path)):
            parser.error('需提供正式金色雙角色 Logo PNG 原檔')
        alpha=float(subprocess.check_output(['convert',path,'-alpha','extract','-format','%[fx:mean]','info:']))
        if alpha<.001:parser.error('Logo 全透明')
        extras['brand/logo.png']=path
        inventory['logo']=True
        continue
    pair=path.stem.removesuffix('--both')
    if pair not in pairs or path.name!=pair+'--both.png':
        parser.error('需以畫風--模板--both.png 命名，確認原畫內同時有鯖魚與花豹 '+path.name)
    if inspect(path)!='png 2480x3508 true':parser.error('原圖須為不透明 2480 × 3508 PNG')
    # Hash decoded pixels, independent of PNG compression or metadata.
    rgb=subprocess.check_output(['convert',path,'-colorspace','sRGB','-depth','8','rgb:-'])
    digest=hashlib.sha256(rgb).hexdigest()
    small=subprocess.check_output(['convert',path,'-colorspace','Gray','-resize','17x16!','-depth','8','gray:-'])
    # Compare both axes and their reflections. Flat regions are excluded
    # from approximate matching because they carry too little information.
    rows=[small[i:i+17] for i in range(0,len(small),17)]
    variants=[]
    for grid in (rows,rows[::-1]):
        for flip in (False,True):
            bits=[]
            for row in grid:
                if flip:row=row[::-1]
                bits.extend('1' if x>y else '0' for x,y in zip(row,row[1:]))
            variants.append(int(''.join(bits),2))
    fingerprint=variants[0]
    for other,entry in inventory['art'].items():
        if other==pair:continue
        if entry['pixels']==digest:parser.error(f'{pair} 與 {other} 像素相同')
        original=int(entry['shape'],16)
        if any(12<v.bit_count()<244 and (v^original).bit_count()<=6 for v in variants):
            parser.error(f'{pair} 與 {other} 構圖指紋高度相似，需重新核實原圖')
    pending[pair]=path
    inventory['art'][pair]={'animals':'both','pixels':digest,'shape':format(fingerprint,'064x')}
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
