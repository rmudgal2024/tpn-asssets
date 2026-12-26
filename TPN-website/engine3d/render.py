import sys,json,base64,subprocess,threading,http.server,functools,time,os
from playwright.sync_api import sync_playwright
cfg=json.load(open(sys.argv[1]));mode=sys.argv[2];a,b=map(float,sys.argv[3].split(',')) if mode=='part' else (0,0)
open('index.html','w').write('<canvas id=o></canvas><script>window.CFG=%s</script><script src=b.js></script>'%json.dumps(cfg)) if mode=='stills' else 0
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q);threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page();pg.on('console',lambda m:print(m.text) if m.type=='error' else 0);pg.on('pageerror',lambda e:print(e))
  pg.goto(f'http://127.0.0.1:{sv.server_port}/index.html');pg.evaluate('init()')
  if mode=='stills':
    os.makedirs('st',exist_ok=True)
    for i,t in enumerate(sys.argv[3].split(',')):
      s=time.time();open(f'st/{i:02d}.jpg','wb').write(base64.b64decode(pg.evaluate('t=>grab(t)',float(t))));print(t,round(time.time()-s,2),flush=True)
  else:
    f=sys.argv[4];ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','tmp_'+f],stdin=subprocess.PIPE)
    for i in range(round(a*30),round(b*30)): ff.stdin.write(base64.b64decode(pg.evaluate('t=>grab(t)',i/30)))
    ff.stdin.close();assert ff.wait()==0;os.rename('tmp_'+f,f)
