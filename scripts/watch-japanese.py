#!/usr/bin/env python3
"""Watch the supplied Japanese HTML folder; sync it into Emma Notes after each save."""
import argparse,os,shutil,subprocess,sys,time,signal,json,fcntl,tempfile,hashlib
from pathlib import Path

REPO=Path(__file__).resolve().parents[1]
DEFAULT=REPO.parent/'日语/日语上册_新版'

def log(message):print(time.strftime('[%H:%M:%S] ')+message,flush=True)

def import_pages(source):
 child=subprocess.Popen([sys.executable,str(REPO/'scripts/import-japanese.py'),str(source)],cwd=REPO)
 try:return child.wait()==0
 except KeyboardInterrupt:
  child.terminate();child.wait();raise

def signature(source):
 result=[]
 for p in sorted(source.glob('*.html')):
  try:stat=p.stat()
  except FileNotFoundError:continue
  result.append((p.name,stat.st_mtime_ns,stat.st_size))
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
   lock.seek(0);log('自动同步已在运行：'+lock.read());lock.close();return 0
  lock.seek(0);lock.truncate();lock.write(json.dumps({'pid':os.getpid(),'source':str(source),'port':args.port if args.dev else None},ensure_ascii=False));lock.flush()
 try:
  def stop(*_):raise KeyboardInterrupt
  signal.signal(signal.SIGTERM,stop)
  if hasattr(signal,'SIGHUP'):signal.signal(signal.SIGHUP,stop)
  log(f'源文件夹：{source}')
  initial=signature(source);log('首次同步…');ok=import_pages(source)
  if args.once:return 0 if ok else 1
  if args.dev:
   command=[node,str(cli),'dev','docs','--host','127.0.0.1','--port',str(args.port)]
   if args.clean_cache:command.append('--clean-cache')
   site=subprocess.Popen(command,cwd=REPO)
  observed=signature(source);applied=initial if ok else None;failed=None if ok else initial;changed=time.monotonic()
  log('正在自动同步；保存 HTML 后会更新网页。按 Ctrl+C 停止。')
  while True:
   if site and site.poll() is not None:return site.returncode or 0
   current=signature(source)
   if current!=observed:observed=current;changed=time.monotonic()
   if current!=applied and current!=failed and time.monotonic()-changed>=args.debounce:
    log('检测到修改，正在同步…')
    if import_pages(source):
     applied=current;failed=None;log('同步完成。')
    else:
     failed=current;log('同步失败；修正源 HTML 并保存后会自动重试。')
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
