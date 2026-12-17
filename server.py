import http.server, json, os, re, socket, sys, threading, urllib.parse, webbrowser
from functools import partial

class Handler(http.server.SimpleHTTPRequestHandler):
    """静的配信 + Range対応（スマホでの動画再生・シークに必要）"""
    def do_GET(self):
        """ローカル確認用: PHPなしで list.php と同じJSONを返す"""
        url = urllib.parse.urlsplit(self.path)
        if url.path != '/list.php':
            return super().do_GET()
        # ?num=20261211 のとき compar20261211 を使い、指定が無ければ compar を使う(数字だけ許可)
        num = urllib.parse.parse_qs(url.query).get('num', [''])[0]
        base = os.path.join(self.directory, 'compar' + num)
        files = lambda d: {f.name: f'{f.stat().st_mtime_ns}-{f.stat().st_size}' for f in os.scandir(d) if f.is_file()}
        if num and not re.fullmatch(r'[0-9]+', num):
            status, data = 400, {'error': 'bad_num'}
        elif num and not os.path.isdir(base):
            status, data = 404, {'error': 'not_found'}
        elif not os.path.isdir(base):
            status, data = 200, {'.': {}}
        else:
            status, data = 200, {'.': files(base), **{d.name: files(d.path) for d in os.scandir(base) if d.is_dir()}}
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_head(self):
        self.left = None
        m = re.match(r'bytes=(\d*)-(\d*)$', self.headers.get('Range', ''))
        path = self.translate_path(self.path)
        if not (m and any(m.groups()) and os.path.isfile(path)):
            return super().send_head()
        size = os.path.getsize(path)
        a, b = m.groups()
        start = int(a) if a else max(size - int(b), 0)
        end = min(int(b), size - 1) if a and b else size - 1
        if start > end:
            return self.send_error(416)
        f = open(path, 'rb')
        f.seek(start)
        self.left = end - start + 1
        self.send_response(206)
        self.send_header('Content-Type', self.guess_type(path))
        self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        self.send_header('Content-Length', str(self.left))
        self.end_headers()
        return f

    def copyfile(self, src, dst):
        if self.left is None:
            return super().copyfile(src, dst)
        while self.left and (d := src.read(min(65536, self.left))):
            dst.write(d)
            self.left -= len(d)

    def end_headers(self):
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def handle(self):
        try:
            super().handle()
        except ConnectionError:
            pass

    def log_message(self, *args):
        pass

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
root = os.path.dirname(os.path.abspath(__file__))
for candidate in range(port, port + 20):  # 使用中なら次の番号で起動
    try:
        server = http.server.ThreadingHTTPServer(('0.0.0.0', candidate), partial(Handler, directory=root))
        port = candidate
        break
    except OSError:
        continue
else:
    sys.exit(f'ポート {port} 以降がすべて使用中です')
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    try:
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except OSError:
        ip = '127.0.0.1'
print(f'PC    : http://localhost:{port}\nPhone : http://{ip}:{port}\nStop  : Ctrl+C')
threading.Timer(0.5, webbrowser.open, [f'http://localhost:{port}']).start()
server.serve_forever()
