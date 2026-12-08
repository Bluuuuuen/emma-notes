#!/usr/bin/env python3
"""Watch the supplied Japanese HTML folder; sync it into Emma Notes after each save."""
import argparse,os,shutil,subprocess,sys,time,signal,json,fcntl,tempfile,hashlib,socket,threading,webbrowser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO=Path(__file__).resolve().parents[1]
DEFAULT=REPO.parent/'日语/日语上册_新版'
# Files in the project that also change the generated website.
INPUTS=['scripts/import-japanese.py','scripts/reader-back.html','scripts/reader-theme.css','japanese-source/data/timings.json']
DATALESS=0x40000000  # macOS: iCloud has moved the file contents off this Mac
RETRY=20

def log(message):print(time.strftime('[%H:%M:%S] ')+message,flush=True)

def fetch_from_icloud(*folders):
 """Download evicted files up front; reading them one by one mid-import can time out."""
 missing=[]
 for folder in folders:
  for root,_,names in os.walk(folder):
   for name in names:
    path=os.path.join(root,name)
    try:
     if getattr(os.lstat(path),'st_flags',0)&DATALESS:missing.append(path)
    except OSError:pass
 if not missing:return
 log(f'有 {len(missing)} 个文件被 iCloud 移到了云端，正在下载…')
 def read(path):
  try:
   with open(path,'rb') as stream:
    while stream.read(1<<20):pass
   return True
  except OSError:return False
 with ThreadPoolExecutor(8) as pool:failed=sum(not ok for ok in pool.map(read,missing))
 if failed:log(f'{failed} 个文件暂时下载失败，请检查网络；稍后会重试。')

def open_when_ready(port,url):
 def wait():
  for _ in range(180):
   if port_busy(port):webbrowser.open(url);return
   time.sleep(1)
 threading.Thread(target=wait,daemon=True).start()

def port_busy(port):
 with socket.socket() as probe:
  probe.settimeout(.5)
  return probe.connect_ex(('127.0.0.1',port))==0

def page_url(port):
 config=(REPO/'docs/.vuepress/config.js').read_text()
 base=config.split('base:',1)[1].split(',')[0].strip().strip('\'"') if 'base:' in config else '/'
 return f'http://127.0.0.1:{port}{base}japanese.html'

def import_pages(source):
 fetch_from_icloud(source,REPO/'docs/.vuepress/public/jp',REPO/'scripts',REPO/'japanese-source')
 child=subprocess.Popen([sys.executable,str(REPO/'scripts/import-japanese.py'),str(source)],cwd=REPO)
 try:return child.wait()==0
 except KeyboardInterrupt:
  child.terminate();child.wait();raise

def signature(source):
 result=[]
 for p in sorted(source.glob('*.html'))+[REPO/name for name in INPUTS]:
  try:stat=p.stat()
  except FileNotFoundError:continue
  result.append((str(p),stat.st_mtime_ns,stat.st_size))
 return tuple(result)

def node_binary():
 if os.environ.get('JAPANESE_NODE'):return os.environ['JAPANESE_NODE']
 found=shutil.which('node')
 # The app-signed helper enforces library validation and cannot load Vite native addons.
 if found and 'ChatGPT.app/Contents/Resources/node' not in found:return found
 candidates=[Path('/opt/homebrew/bin/node'),Path('/usr/local/bin/node'),Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node']
 return next((str(p) for p in candidates if p.is_file()),None)

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--source',type=Path,default=Path(os.environ.get('JAPANESE_SOURCE',DEFAULT)))
 parser.add_argument('--dev',action='store_true',help='Also run VuePress with live reload')
 parser.add_argument('--clean-cache',action='store_true')
 parser.add_argument('--open',action='store_true',help='Open the preview in the browser when ready')
 parser.add_argument('--once',action='store_true',help='Sync once and exit')
 parser.add_argument('--port',type=int,default=8870)
 parser.add_argument('--interval',type=float,default=1)
 parser.add_argument('--debounce',type=float,default=1.5)
 args=parser.parse_args();source=args.source.expanduser().resolve()
 if not source.is_dir():parser.error(f'找不到日语 HTML 文件夹：{source}。可用 --source 指定新位置。')
 site=None
 if args.dev:
  node=node_binary();cli=REPO/'node_modules/.bin/vuepress'
  if not node or not cli.exists():parser.error('本地预览需要 Node.js 和项目依赖。请先在项目目录运行 yarn install。')
 lock=None
 if not args.once:
  lockpath=Path(tempfile.gettempdir())/('emma-japanese-sync-'+hashlib.sha256(str(REPO).encode()).hexdigest()[:16]+'.lock')
  lock=lockpath.open('a+')
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:
   lock.seek(0);running=json.loads(lock.read() or '{}');lock.close()
   log('自动同步已经在运行，不需要重复启动。')
   if args.open and running.get('port'):webbrowser.open(page_url(running['port']))
   return 0
  lock.seek(0);lock.truncate();lock.write(json.dumps({'pid':os.getpid(),'source':str(source),'port':args.port if args.dev else None},ensure_ascii=False));lock.flush()
 try:
  def stop(*_):raise KeyboardInterrupt
  signal.signal(signal.SIGTERM,stop)
  if hasattr(signal,'SIGHUP'):signal.signal(signal.SIGHUP,stop)
  log(f'源文件夹：{source}')
  initial=signature(source);log('首次同步…');ok=import_pages(source)
  if args.once:return 0 if ok else 1
  if args.dev:
   if port_busy(args.port):
    log(f'端口 {args.port} 已被占用。请关闭占用它的程序，或加 --port 换一个端口。');return 1
   fetch_from_icloud(REPO/'node_modules',REPO/'docs')
   command=[node,str(cli),'dev','docs','--host','127.0.0.1','--port',str(args.port)]
   if args.clean_cache:command.append('--clean-cache')
   site=subprocess.Popen(command,cwd=REPO)
   log('本地预览：'+page_url(args.port))
   if args.open:open_when_ready(args.port,page_url(args.port))
  observed=signature(source);applied=initial if ok else None;failed=None if ok else initial;changed=failed_at=time.monotonic()
  log('正在自动同步；保存 HTML 后会更新网页。按 Ctrl+C 停止。')
  while True:
   if site and site.poll() is not None:return site.returncode or 0
   current=signature(source)
   if current!=observed:observed=current;changed=time.monotonic()
   # A failure may be temporary (iCloud, a half-saved file), so try again after a pause.
   due=current!=failed or time.monotonic()-failed_at>=RETRY
   if current!=applied and due and time.monotonic()-changed>=args.debounce:
    log('检测到修改，正在同步…')
    if import_pages(source):
     applied=current;failed=None;log('同步完成。')
    else:
     failed=current;failed_at=time.monotonic();log(f'同步失败，{RETRY} 秒后自动重试。')
   time.sleep(max(.05,args.interval))
 except KeyboardInterrupt:
  log('自动同步已停止。');return 0
 finally:
  if site and site.poll() is None:
   site.terminate()
   try:site.wait(timeout=5)
   except subprocess.TimeoutExpired:site.kill();site.wait()
  if lock:lock.close()

if __name__=='__main__':sys.exit(main())
