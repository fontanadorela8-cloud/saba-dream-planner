"""Bundle a built preview for offline review. Only embed files in the staging folder."""
import base64,json,mimetypes,re,sys,hashlib,struct
from pathlib import Path

root=Path(sys.argv[1])
html=(root/'index.html').read_text()
css=(root/'style.css').read_text()
html=html.replace('<link rel="stylesheet" href="./style.css">','<style>'+css+'</style>')
files={}
for path in (root/'assets').rglob('*'):
    if path.is_file():
        content=base64.b64encode(path.read_bytes()).decode()
        files[str(path.relative_to(root/'assets'))]='data:'+mimetypes.guess_type(path)[0]+';base64,'+content
html=html.replace('<script src="./inventory.js">','<script>window.embedded='+json.dumps(files)+'</script><script src="./inventory.js">')
if len(sys.argv)>3:
    catalog=json.loads((root/'catalog.js').read_text().split('=',1)[1].strip(' ;\n'))
    keys={f'{style[0]}--P{i:02}' for style in catalog['styles'] for i,_ in enumerate(catalog['templates'],1)}
    drafts={}
    seen=set()
    for filename in sys.argv[3:]:
        path=Path(filename)
        pair=path.name.removesuffix('-draft.png')
        raw=path.read_bytes()
        digest=hashlib.sha256(raw).hexdigest()
        if pair not in keys or pair in drafts or digest in seen:
            raise ValueError(f'試稿代碼錯誤或重複 {path.name}')
        if not raw.startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError('試稿必須為 PNG')
        width,height=struct.unpack('>II',raw[16:24])
        if abs(width/height-210/297)>.005:
            raise ValueError('試稿須為 A4 直式比例')
        seen.add(digest)
        drafts[pair]={'size':f'{width} × {height}', 'url':'data:image/png;base64,'+base64.b64encode(raw).decode()}
    html=html.replace('<script>window.embedded=', '<script>window.reviewDrafts='+json.dumps(drafts)+';window.embedded=')
def inline(match):
    js=(root/match[1]).read_text().replace('</script','<\\/script')
    return '<script>'+js+'</script>'
html=re.sub(r'<script src="\./([\w-]+\.js)"></script>',inline,html)
Path(sys.argv[2]).write_text(html)
