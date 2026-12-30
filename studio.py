import os, sys, json, threading, time, secrets, subprocess, urllib.request, webbrowser, re, traceback
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import quote, unquote
here=Path(__file__).resolve().parent
root=here
pics=root/'output'/'Dasheng'
pics.mkdir(parents=True,exist_ok=True)
url='http://127.0.0.1:8197'
api='http://127.0.0.1:8188/api/'
client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
def call(path,data=None):
    req=urllib.request.Request(api+path,None if data is None else json.dumps(data).encode(),{'Content-Type':'application/json'})
    with client.open(req,timeout=8) as r:return json.load(r)
def loras():
    return call('object_info/LoraLoaderModelOnly')['LoraLoaderModelOnly']['input']['required']['lora_name'][0]
styles={'日系动漫':'detailed anime illustration, expressive eyes, clean line art','东方国风':'Chinese ink wash painting, traditional Chinese aesthetics, soft watercolor, rice paper texture','赛博朋克':'cyberpunk anime illustration, dramatic cinematic lighting, neon cyan and magenta, futuristic city, sharp detail','治愈水彩':'delicate watercolor illustration, soft pastel palette, warm light, paper texture','像素艺术':'pixel art, retro game illustration, limited color palette, crisp pixels','自由创作':''}
sizes=['1024x1024','832x1216','1216x832','768x1344','1344x768','768x768']
examples=['孙悟空坐在电脑前研究AI，戴着墨镜，抽着雪茄，霸气一点','穿绿色连帽衫的棕发女孩坐在咖啡馆窗边，双手捧着咖啡，温暖的午后阳光','银发蓝眼的女孩，微笑，柔和的窗光，头像特写']
gloss=dict(zip(examples,['Sun Wukong, adult Monkey King with golden fur, majestic golden crown, wearing dark sunglasses, smoking a cigar, red cape, sitting at a desk studying artificial intelligence on glowing computer monitors, confident powerful expression, upper body portrait','1girl, solo, upper body, long brown hair, green hoodie, sitting at a cafe table holding a coffee cup, warm afternoon light','1girl, solo, portrait, face close-up, silver hair, blue eyes, gentle smile, soft window light']))
gloss.update({'孙悟空':'Sun Wukong, the Monkey King','齐天大圣':'Sun Wukong, the Monkey King','戴着墨镜':'wearing sunglasses','抽着雪茄':'smoking a cigar','霸气一点':'powerful imposing expression','赛博朋克':'cyberpunk','国风':'traditional Chinese style'})
lock=threading.Lock()
translator=None
def translate(s):
    global translator
    s=s.strip()
    if s in gloss:return gloss[s]
    parts=[p.strip() for p in re.split('[，。；、\\n]+',s) if p.strip()]
    out=[gloss.get(p,p) for p in parts]
    ids=[i for i,p in enumerate(out) if re.search('[一-鿿]',p)]
    if ids:
        with lock:
            if translator is None:
                if not (here/'translate'/'source.spm').is_file():raise ValueError('Missing translation files')
                import torch
                torch.set_num_threads(4)
                from transformers import MarianTokenizer,MarianMTModel
                p=str(here/'translate')
                translator=(MarianTokenizer.from_pretrained(p,local_files_only=True),MarianMTModel.from_pretrained(p,local_files_only=True,weights_only=True).eval())
            t,m=translator
            toks=t([out[i] for i in ids],padding=True,return_tensors='pt')
            vals=t.batch_decode(m.generate(**toks,max_new_tokens=160,num_beams=2),skip_special_tokens=True)
            for i,v in zip(ids,vals):out[i]=v.strip(' .')
    return ', '.join(out)
def draw(d):
    s=d['prompt'].strip()
    if not s or len(s)>400 or d['size'] not in sizes or d['style'] not in styles:raise ValueError()
    l=d['lora']
    if l and l not in loras():raise ValueError()
    count=int(d['count'])
    if not 1<=count<=4:raise ValueError()
    text=', '.join(filter(None,[translate(s),styles[d['style']]]))
    turbo=l=='anima-turbo-lora-v0.2.safetensors'
    g=json.loads((here/('turbo.json' if turbo else 'single.json')).read_text('utf-8-sig'))
    w,h=map(int,d['size'].split('x'))
    g['4']['inputs'].update(width=w,height=h)
    g['6']['inputs']['text']=text
    if l:g['5']['inputs'].update(lora_name=l,strength_model=1 if turbo else max(0,min(1.5,float(d['strength']))))
    else:
        del g['5']
        g['8']['inputs']['model']=['1',0]
    g['10']['inputs']['filename_prefix']='Dasheng/Studio'
    ids=[]
    for i in range(count):
        g['8']['inputs']['seed']=secrets.randbits(48)
        ids.append(call('prompt',{'prompt':g})['prompt_id'])
    return {'jobs':ids,'text':text}
class Handler(BaseHTTPRequestHandler):
    def send(self,data,kind='application/json',status=200):
        if not isinstance(data,bytes):data=json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.headers.get('Host')!='127.0.0.1:8197':return self.send_error(403)
        p=self.path.split('?')[0]
        try:
            if p=='/':return self.send((here/'index.html').read_bytes(),'text/html; charset=utf-8')
            if p=='/ping':return self.send('DashengStudio')
            if p=='/config':return self.send(dict(loras=loras(),styles=list(styles),sizes=sizes,examples=examples))
            if p=='/gallery':return self.send([quote(f.name) for f in sorted(pics.glob('*.png'),key=lambda x:x.stat().st_mtime,reverse=True) if not f.is_symlink()])
            if p.startswith('/img/'):
                f=(pics/unquote(p[5:])).resolve()
                if f.parent==pics.resolve() and f.suffix.lower()=='.png' and f.is_file():return self.send(f.read_bytes(),'image/png')
            if re.fullmatch('/job/[a-f0-9-]{36}',p):
                j=p[5:]
                r=call('history/'+j).get(j)
                if not r:return self.send({'state':'pending'})
                if r['status']['status_str']!='success':return self.send({'state':'error'})
                return self.send({'state':'done','file':quote(r['outputs']['10']['images'][0]['filename'])})
            self.send_error(404)
        except Exception:self.send({'error':'连接绘画引擎中'},status=503)
    def do_POST(self):
        if self.headers.get('Origin')!=url or self.headers.get('Host')!='127.0.0.1:8197' or self.path not in ['/draw','/translate']:return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<=10000:raise ValueError()
            d=json.loads(self.rfile.read(n))
            if not 0<len(d['prompt'].strip())<=400:raise ValueError()
            self.send(draw(d) if self.path=='/draw' else {'text':translate(d['prompt'])})
        except Exception:
            traceback.print_exc()
            self.send({'error':'没有完成，请检查描述、模型和启动窗口。'},status=400)
if __name__=='__main__':
    silent='--silent' in sys.argv
    try:server=ThreadingHTTPServer(('127.0.0.1',8197),Handler)
    except OSError:
        if json.load(client.open(url+'/ping',timeout=3))=='DashengStudio' and not silent:webbrowser.open(url)
        sys.exit()
    child=None
    try:
        try:loras()
        except Exception:
            child=subprocess.Popen([sys.executable,'-s','ComfyUI/main.py','--windows-standalone-build','--disable-auto-launch','--offline','--listen','127.0.0.1','--output-directory',str(root/'output')],cwd=root/'ComfyUI_windows_portable')
        print(url,flush=True)
        if not silent:webbrowser.open(url)
        server.serve_forever()
    finally:
        if child and child.poll() is None:child.terminate()

