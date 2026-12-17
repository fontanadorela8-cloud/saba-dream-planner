"""Local-only Intel Arc queue. Never writes to the public site or pushes to Git."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import time

from PIL import Image, ImageStat
from engine import Arc

ROOT = Path(__file__).resolve().parents[1]
SIZE = (2480, 3508)

def js(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8').split('=',1)[1].strip(' ;\r\n'))

def jobs():
    catalog = js('catalog.js')
    expected = {f'{style[0]}--P{i:02}': (style[1], item[0])
                for style in catalog['styles'] for i,item in enumerate(catalog['templates'],1)}
    with (ROOT/'ASSETS.csv').open(encoding='utf-8-sig') as f:
        records = list(csv.reader(f))[1:]
    if len(catalog['styles'])!=24 or len(catalog['templates'])!=16 or len(records)!=384:
        raise ValueError('目錄數量錯誤')
    for col in (0,3,5,6):
        if len({r[col] for r in records})!=384:
            raise ValueError('重複編號、檔名、種子或提示')
    for pair,style,title,filename,_,seed,prompt in records:
        if expected.get(pair)!=(style,title) or filename!=pair+'--both.png':
            raise ValueError('素材目錄錯誤 '+pair)
        if not all(word in prompt.lower() for word in ('mackerel','leopard')):
            raise ValueError('提示缺少角色 '+pair)
    return records

def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix+'.tmp')
    tmp.write_bytes(data)
    tmp.replace(path)

def save_image(img,path,fmt,**kwargs):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp = path.with_suffix(path.suffix+'.tmp')
    img.save(tmp,format=fmt,**kwargs)
    tmp.replace(path)

def assemble(site):
    site.mkdir(parents=True,exist_ok=True)
    for name in ['app.js','index.html','artwork.js','catalog.js','palettes.js']:
        shutil.copyfile(ROOT/name, site/name)
    shutil.copyfile(ROOT.parent/'style.css',site/'style.css')
    target=site/'assets/demo/characters.webp'
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(ROOT.parent/'assets/demo/characters.webp',target)
    manifest=site/'inventory.js'
    if not manifest.exists():
        shutil.copyfile(ROOT/'inventory.js',manifest)
        for folder in ('brand','fonts','original','preview','thumb'):
            if (ROOT/'assets'/folder).is_dir():
                shutil.copytree(ROOT/'assets'/folder,site/'assets'/folder,dirs_exist_ok=True)
    inventory=js(manifest)
    for key,rel in [('logo','brand/logo.png'),('font','fonts/F04.woff2')]:
        if inventory[key] and not (site/'assets'/rel).exists():
            raise RuntimeError('缺少登錄的素材 '+rel)
    for pair in inventory['art']:
        for folder in ('original','preview','thumb'):
            if not (site/'assets'/folder/(pair+'.webp')).is_file():
                raise RuntimeError('缺少已登錄的檔案 '+pair+' '+folder)
    return inventory

class Reject(Exception):
    pass

def inspect_image(image, inventory):
    if image.size!=SIZE or image.mode!='RGB':
        raise Reject('尺寸或色彩格式錯誤')
    gray=image.convert('L')
    stats=ImageStat.Stat(gray)
    if stats.stddev[0]<12 or gray.histogram()[255]/(SIZE[0]*SIZE[1])>.45:
        raise Reject('低對比或過多純白')
    for x in (0,SIZE[0]-128):
        for y in (0,SIZE[1]-128):
            if gray.crop((x,y,x+128,y+128)).getextrema()[0]>249:
                raise Reject('角落疑似空白')
    digest=hashlib.sha256(image.tobytes()).hexdigest()
    sample=gray.resize((17,16),Image.Resampling.LANCZOS)
    shapes=[]
    for a in (sample,sample.transpose(Image.Transpose.FLIP_TOP_BOTTOM)):
        for b in (a,a.transpose(Image.Transpose.FLIP_LEFT_RIGHT)):
            shapes.append(int(''.join('1' if b.getpixel((x,y))>b.getpixel((x+1,y)) else '0'
                                      for y in range(16) for x in range(16)),2))
    for pair,entry in inventory['art'].items():
        if digest==entry['pixels'] or any((h^int(entry['shape'],16)).bit_count()<=6 for h in shapes):
            raise Reject('疑似重複或鏡像 '+pair)
    return {'pixels':digest,'shape':f'{shapes[0]:064x}'}

def integrate(image,pair,entry,site,inventory):
    for folder,width,q in [('thumb',240,82),('preview',1240,92),('original',2480,97)]:
        output=image if width==SIZE[0] else image.resize((width,round(width*SIZE[1]/SIZE[0])),Image.Resampling.LANCZOS)
        path=site/'assets'/folder/(pair+'.webp')
        save_image(output,path,'WEBP',quality=q)
        with Image.open(path) as check:
            check.load()
            if check.size!=output.size: raise RuntimeError('輸出尺寸錯誤')
    inventory['art'][pair]=entry
    atomic(site/'inventory.js',('const inventory = '+json.dumps(inventory)+';\n').encode())

def process(engine,queue,work,inventory,attempts):
    site=work/'site'
    started=time.monotonic()
    accepted=0
    for index,(pair,_,_,filename,_,seed,prompt) in enumerate(queue,1):
        for attempt in range(attempts):
            current=int(seed)+attempt*1000003
            candidate=work/'pending'/f'{pair}-{engine.mode}-{current}.png'
            failed=work/'rejected'/candidate.name
            if failed.exists():continue
            print(f'[{index}/{len(queue)}] {pair} 候選 {attempt+1}',flush=True)
            tick=time.monotonic()
            record={'model':engine.mode,'pair':pair,'seed':current,'resumed':candidate.exists()}
            if candidate.exists():
                with Image.open(candidate) as im: image=im.copy()
            else:
                image=engine.generate(prompt,current)
                save_image(image,candidate,'PNG',compress_level=2)
            record['generation_seconds']=None if record['resumed'] else round(time.monotonic()-tick,2)
            try:
                entry=inspect_image(image,inventory)
                detected,counts=engine.detect(image)
                record['fish_leopard_boxes']=counts
                if not detected:raise Reject('未同時檢出魚與豹，請複核')
                entry.update(model=engine.mode,animals='both',review='automatic',seed=current)
                original=work/'accepted'/filename
                original.parent.mkdir(exist_ok=True)
                if original.exists() and original.read_bytes()!=candidate.read_bytes():
                    raise RuntimeError('保護現有原稿，未覆寫 '+str(original))
                if not original.exists():atomic(original,candidate.read_bytes())
                integrate(image,pair,entry,site,inventory)
                candidate.unlink()
                accepted+=1
                record['status']='自動初篩通過，待人工驗收'
            except Reject as problem:
                failed.parent.mkdir(exist_ok=True)
                candidate.replace(failed)
                record['status']=str(problem)
            elapsed=time.monotonic()-started
            record['seconds']=round(time.monotonic()-tick,2)
            record['imported']=len(inventory['art'])
            record['eta_hours']=round((len(queue)-index)*elapsed/index/3600,2)
            with (work/'events.jsonl').open('a',encoding='utf-8') as stream:
                stream.write(json.dumps(record,ensure_ascii=False)+'\n')
            print(f"{record['status']}，{record['seconds']} 秒，已匯入 {record['imported']}/384，本輪約剩 {record['eta_hours']} 小時",flush=True)
            if pair in inventory['art']:break
    return accepted

def benchmark(engine,row,work,load_seconds):
    pair,_,_,_,_,seed,prompt=row
    target=work/'benchmark'/engine.mode
    sync=engine.torch.xpu.synchronize
    sync()
    start=time.perf_counter()
    image=engine.generate(prompt,int(seed))
    sync()
    seconds=time.perf_counter()-start
    if image.size!=SIZE:raise ValueError('測速尺寸錯誤')
    save_image(image,target/(pair+'.png'),'PNG',compress_level=2)
    data=dict(pair=pair,seed=int(seed),gpu=engine.gpu,model=engine.mode,steps=engine.steps,
              size=SIZE,load_seconds=round(load_seconds,3),generation_seconds=round(seconds,3),
              first_pass_hours_excluding_checks=round(seconds*384/3600,2))
    atomic(target/'result.json',json.dumps(data,ensure_ascii=False,indent=2).encode())
    print(f"{engine.mode} {engine.steps} 步，單張 {seconds:.2f} 秒，384 張純生成約 {seconds*384/3600:.2f} 小時")
    print('未含安裝、載入、存檔、初篩及重試。測速結果位於',target)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',choices=['fast','standard'],default='standard')
    parser.add_argument('--benchmark',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--limit',type=int,default=384)
    parser.add_argument('--attempts',type=int,default=2)
    parser.add_argument('--work',type=Path,default=ROOT/'arc/work')
    args=parser.parse_args()
    if args.limit<1 or args.attempts<1:parser.error('參數須為正整數')
    rows=jobs()
    work=args.work.resolve()
    if args.benchmark and not args.check:
        start=time.perf_counter()
        engine=Arc(args.model,benchmark=True)
        benchmark(engine,rows[0],work,time.perf_counter()-start)
        return
    inventory=assemble(work/'site')
    queue=[row for row in rows if row[0] not in inventory['art'] and any(
        not (work/'rejected'/f'{row[0]}-{args.model}-{int(row[5])+a*1000003}.png').exists()
        for a in range(args.attempts))][:args.limit]
    print(f"24 × 16 = {len(rows)}，已登錄 {len(inventory['art'])}，本輪待處理 {len(queue)}")
    if args.check or not queue:return
    if shutil.disk_usage(work).free < 1024**3*25:
        raise RuntimeError('工作磁碟請預留至少 25 GiB，模型快取另計')
    engine=Arc(args.model)
    accepted=process(engine,queue,work,inventory,args.attempts)
    print(f'新增 {accepted}，本輪未通過 {len(queue)-accepted}，完整紀錄 {work/"events.jsonl"}')
    print('請用 Preview.cmd 檢視本機審稿網站')

if __name__=='__main__':
    main()
