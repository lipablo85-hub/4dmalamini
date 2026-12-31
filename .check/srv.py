import http.server,sys,os,gzip,mimetypes,functools
root=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def do_GET(s):
        p=s.path.split('?')[0].split('#')[0]; f=root+p+('index.html' if p.endswith('/') else '')
        if not os.path.isfile(f): b=b'nf'; s.send_response(404); t='text/plain'
        else: b=open(f,'rb').read(); s.send_response(200); t=mimetypes.guess_type(f)[0] or 'application/octet-stream'
        if t.startswith('text') or 'json' in t or 'javascript' in t: b=gzip.compress(b,6); s.send_header('Content-Encoding','gzip'); t+='; charset=utf-8' if t.startswith('text') else ''
        s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
http.server.ThreadingHTTPServer(('127.0.0.1',int(sys.argv[2])),H).serve_forever()
