from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser

class Preview(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        super().end_headers()

if __name__=='__main__':
    root=Path(__file__).resolve().parent/'work/site'
    if not (root/'index.html').is_file():
        raise SystemExit('請先執行 Start.cmd')
    with ThreadingHTTPServer(('127.0.0.1',18732),partial(Preview,directory=str(root))) as server:
        url='http://127.0.0.1:18732/'
        print(url,'保持視窗開啟，重新整理可查看新匯入作品。按 Ctrl+C 結束。',flush=True)
        webbrowser.open(url)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
