"""Bundle a built preview for offline review. Only embed files in the staging folder."""
import base64,json,mimetypes,re,sys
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
    draft=Path(sys.argv[3])
    data='data:image/png;base64,'+base64.b64encode(draft.read_bytes()).decode()
    html=html.replace('<script>window.embedded=', '<script>window.reviewDrafts='+json.dumps({'01--P01':data})+';window.embedded=')
def inline(match):
    js=(root/match[1]).read_text().replace('</script','<\\/script')
    return '<script>'+js+'</script>'
html=re.sub(r'<script src="\./([\w-]+\.js)"></script>',inline,html)
Path(sys.argv[2]).write_text(html)
