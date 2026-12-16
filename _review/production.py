"""Generate a per-page brief, missing-art ledger, or local sd-cli candidate."""
import argparse,csv,hashlib,json,shutil,subprocess,tempfile
from pathlib import Path

root=Path(__file__).resolve().parent
def read(name):
    return json.loads((root/(name+'.js')).read_text().split('=',1)[1].strip(' ;\n'))
catalog=read('catalog')
inventory=read('inventory')
worlds=[
 'watercolor roses and a sunlit lily pond beside a Victorian conservatory',
 'midnight fairy castle and a stream of falling stars in ultramarine gouache',
 'Parisian silk ribbons and a pastel canal cafe in delicate Belle Epoque ink',
 'mossy spring under a cedar canopy, translucent woodland watercolor',
 'gilded ginkgo fan leaves and an art nouveau reflecting pool on malachite',
 'city rooftop water garden, couture brushwork and restrained fashion ink',
 'Nordic timber jetty by a still fjord, cozy muted screenprint',
 'old harbor and canvas luggage, layered travel journal pen and wash',
 'cubist marina collage of angular overlapping torn painted papers',
 'textured lapis, rust and ochre impasto of an ancient mineral spring',
 'storybook lantern mushrooms and a stream under a willow, colored pencil',
 'impressionist broken reflections of umbrellas on a rainy river promenade',
 'cinematic Japanese coastal railway in summer oils and peach clouds',
 'surreal tidal clock with ripples of sound on indigo linen',
 'minimalist tidal dunes in negative space and spare vermilion ink',
 'Korean fashion webtoon at a modern glass seaside pavilion',
 'wobbly thick childlike felt pen monsters and a jewel puddle',
 'deadpan monochrome indie comic at a tiny flooded office',
 'quirky Korean pastel sticker illustration in a bubble tea lagoon',
 'French naive folk painting of a dancing village and a river',
 'furious wax crayon scribbles at a stormy orange beach',
 'absurd surreal floating bathtub town among clouds',
 'relaxed Japanese ink doodles at a sleepy riverside bathhouse',
 'tactile handcrafted polymer clay creatures at a miniature bay']
plots=[
 'watch one golden wish seed rise between their noses at sunrise',
 'raise a pennant together on a little rock summit',
 'follow a spiraling flock of twelve migrating birds',
 'exchange a snowflake for a cherry blossom under four seasonal branches',
 'sail a crescent moon skiff through an illuminated arch',
 'stack smooth pebbles in a growing tower beside a dripping fountain',
 'release a kite tied to tiny colorful keepsake charms',
 'observe their reflections beside floating autumn memory lanterns',
 'guard a pearl in a little open treasure chest among shells',
 'shelter together under a curled leaf as rain turns to sunlight',
 'stretch and leap through a ribbon of fresh morning spray',
 'discover a glowing pop-up forest rising out of an open book',
 'navigate by a brass compass on a drifting raft',
 'pass a red thread between the riverbanks in a gentle reunion',
 'finish a miniature bamboo bridge with a final plank',
 'offer each other a single glowing flower at dusk']
angles=['low waterline view','oblique aerial view','side profile with layered depth',
        'through a foreground arch','wide diagonal sweep','view from a curving bank',
        'intimate three-quarter portrait','reflected upside-down skyline']
jobs={}
for i,(style,name,*_) in enumerate(catalog['styles']):
    for j,(title,*_) in enumerate(catalog['templates']):
        pair=f'{style}--P{j+1:02}'
        seed=int(hashlib.sha256(pair.encode()).hexdigest()[:7],16)
        angle=angles[(i+3*j)%len(angles)]
        prompt=(f'One original full-bleed portrait artwork, A4 2480x3508. {worlds[i]}. '
                'Two distinct lively characters: a blue silver mackerel fish with dark wavy dorsal stripes and forked tail, '
                'and a golden leopard with black rosettes. Both clearly present in the same scene. '
                f'They {plots[j]}. {angle}. '
                f'Place the {"leopard" if seed%2 else "fish"} on lower left and the other at lower center. '
                'Keep both faces in the lowest 16 percent. Reserve quiet lower right for future branding. '
                'Light low contrast painted atmosphere across the central writing area with delicate texture to all edges. '
                'Fresh composition, no lettering, logo, panels, collage of pages, tables or borders.')
        jobs[pair]=(name,title,prompt,seed)
assert len(jobs)==384 and len({row[2] for row in jobs.values()})==384
parser=argparse.ArgumentParser()
parser.add_argument('page',nargs='?')
parser.add_argument('--missing',action='store_true',help='逐張處理尚未匯入且無候選稿的配對')
parser.add_argument('--ledger',type=Path)
parser.add_argument('--model',type=Path,help='local licensed SDXL checkpoint for stable-diffusion.cpp')
parser.add_argument('--output',type=Path,default=Path('candidates'))
args=parser.parse_args()
if args.ledger:
    with args.ledger.open('w',encoding='utf-8-sig') as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow(['編號','畫風','模板','核對雙角色後的交付檔名','狀態','生成種子','單張生成提示'])
        for pair,(name,title,prompt,seed) in jobs.items():
            w.writerow([pair,name,title,pair+'--both.png','已匯入待驗收' if pair in inventory['art'] else '缺正式原圖',seed,prompt])
if args.page and args.missing:parser.error('單張與缺件模式請擇一')
if args.missing:
    queue=[pair for pair in jobs if pair not in inventory['art'] and not (args.output/(pair+'.png')).exists()]
elif args.page in jobs:
    queue=[args.page]
elif not args.page and args.ledger:
    raise SystemExit()
else:parser.error('請指定畫風--模板，例如 01--P01')
if not args.model:
    for pair in queue:print(pair,jobs[pair][2],sep='\t')
    raise SystemExit()
if not args.model.is_file() or not shutil.which('sd-cli'):parser.error('需要本機 sd-cli 及可使用的模型檔')
args.output.mkdir(exist_ok=True,parents=True)
for pair in queue:
    _,_,prompt,seed=jobs[pair]
    dest=args.output/(pair+'.png')
    if dest.exists():parser.error('候選稿已存在，請改用其他輸出目錄')
    print(pair,flush=True)
    with tempfile.TemporaryDirectory(dir=args.output) as temp:
        raw=Path(temp)/'render.png'
        subprocess.run(['sd-cli','-m',str(args.model),'-p',prompt,'-W','2496','-H','3520',
                        '-s',str(seed),'--steps','32','-o',str(raw)],check=True)
        size=subprocess.check_output(['identify','-format','%wx%h',raw],text=True)
        if size!='2496x3520':parser.error('模型輸出尺寸不符，未放大')
        candidate=Path(temp)/'candidate.png'
        subprocess.run(['convert',raw,'-gravity','center','-crop','2480x3508+0+0','+repage',candidate],check=True)
        candidate.replace(dest)
print('僅為候選稿，核實魚、豹、獨立構圖及畫質後才可命名為 --both.png')
