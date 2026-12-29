#!/usr/bin/env python3
"""Import the beginner Japanese lesson pages into the website without re-encoding audio."""
import argparse,base64,hashlib,html,json,re,shutil,os,tempfile
from pathlib import Path

COURSE='ja/beginner'  # <language>/<level>: used for lesson pages and data
# The same Google Analytics tag as the site (docs/.vuepress/config.js); these static pages do not get it from there.
ANALYTICS='''<script async src="https://www.googletagmanager.com/gtag/js?id=G-S7DJHSYSV7"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-S7DJHSYSV7');</script>
'''

def unit_data(titles,index):
 """Group lessons by the units listed in the reader index; the Japanese home page reads this."""
 titles=dict(titles);units=[]
 for heading,body in re.findall(r'<section class="unit"><h2>(.*?)</h2>(.*?)</section>',index,re.S):
  numbers=[int(n) for n in re.findall(r'href="lesson-(\d+)\.html"',body)]
  units.append({'title':heading.split(None,1)[-1].strip(),'lessons':[{'n':n,'title':titles[n]} for n in numbers]})
 return json.dumps({'course':COURSE,'units':units},ensure_ascii=False,indent=1)+'\n'

def write_changed(path,content):
 data=content.encode('utf-8') if isinstance(content,str) else content
 if path.exists() and path.read_bytes()==data:return
 path.parent.mkdir(parents=True,exist_ok=True)
 fd,name=tempfile.mkstemp(dir=path.parent,prefix='.'+path.name+'.',suffix='.tmp')
 try:
  with os.fdopen(fd,'wb') as stream:stream.write(data)
  os.chmod(name,0o644);os.replace(name,path)
 finally:
  if os.path.exists(name):os.unlink(name)

def apply_timings(text,number,overrides):
 """Replace clip boundaries that were checked against the recordings (content/<language>/<level>/timings.json)."""
 fixes=overrides.get(number)
 if not fixes:return text
 match=re.search(r'(<script type="application/json" id="data">)(.*?)(</script>)',text,re.S)
 if not match:raise ValueError(f'lesson {number}: missing timing data')
 data=json.loads(match[2])
 for kind,index in [('sent','i'),('vocab','k')]:
  for clip in data[kind]:
   fix=fixes.get(kind,{}).get(str(clip[index]))
   if not fix:continue
   current=[clip['s'],clip['e']]
   # A boundary that changed in the source since it was checked wins over the stored fix.
   if current==fix['was']:clip['s'],clip['e']=fix['now']
   elif current!=fix['now']:print(f'注意：第 {number} 课 {kind} {clip[index]} 的源时间已变化，未套用修正。')
 return text[:match.start(2)]+json.dumps(data,ensure_ascii=False)+text[match.end(2):]

INDEX_STYLE='<style>body.idx main,body.idx .top{max-width:660px}.idx li{gap:10px}.idx li a{gap:14px}.idx li a.tqlink{flex:0 0 auto;display:inline-block;margin:0;padding:3px 16px;border:1px solid #d5cbb4;border-radius:999px;font-size:13px;line-height:1.7;letter-spacing:.08em;color:var(--acc);text-decoration:none;transition:background-color .2s,color .2s,border-color .2s}.idx li a.tqlink:hover,.idx li a.tqlink:focus-visible{background:var(--acc);border-color:var(--acc);color:#fff}@media(min-width:1240px){body.idx main,body.idx .top{max-width:1240px}body.idx main{display:grid;grid-template-columns:1fr 1fr;column-gap:48px;align-content:start}body.idx main>:not(.unit){grid-column:1/-1}.idx li{gap:8px}.idx li a{gap:8px}.idx li b{min-width:3.8em}.idx li a.tqlink{padding:3px 10px}}</style>'

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('source',type=Path)
 parser.add_argument('--translation-data',type=Path)
 args=parser.parse_args();repo=Path(__file__).resolve().parents[1]
 required=['index.html']+[f'{kind}-{n:02d}.html' for kind in ['lesson','translate'] for n in range(1,25)]
 for name in required:
  page=args.source/name
  if not page.is_file():raise ValueError(f'源文件未就绪：{page}')
  text=page.read_text()
  if '<body' not in text.lower() or not text.rstrip().lower().endswith('</html>'):raise ValueError(f'源文件尚未保存完整：{page}')
 output=repo/'docs/.vuepress/public/learn'/COURSE;audio=output/'audio';audio.mkdir(parents=True,exist_ok=True)
 config=(repo/'docs/.vuepress/config.js').read_text();base=re.search(r"base:\s*['\"]([^'\"]+)",config)[1].rstrip('/')
 manifest={'source':args.source.name,'pages':{},'audio':{}}
 timing_file=repo/f'content/{COURSE}/timings.json'
 overrides=json.loads(timing_file.read_text()) if timing_file.exists() else {}
 back=(repo/'scripts/reader-back.html').read_text()
 titles=[]
 for path in sorted(args.source.glob('*.html')):
  raw=path.read_bytes()
  assets=[];text=raw.decode('utf-8');n=re.search(r'lesson-(\d+)\.html',path.name)
  if n:
   number=n[1]
   text=apply_timings(text,number,overrides)
   for tag,name in [('a-lesson','lesson'),('a-vocab','vocab')]:
    pattern=rf'<script\b[^>]*\bid="{tag}"[^>]*>(.*?)</script>'
    match=re.search(pattern,text,re.S)
    if not match:raise ValueError(f'{path.name}: missing {tag}')
    data=base64.b64decode(match[1]);dest=audio/f'{name}-{number}.mp3';assets.append((dest,data))
    manifest['audio'][dest.name]=hashlib.sha256(data).hexdigest();text=text[:match.start()]+text[match.end():]
   pattern=r'<script\b[^>]*\bid="x-clips"[^>]*>(.*?)</script>'
   match=re.search(pattern,text,re.S)
   if not match:raise ValueError(f'{path.name}: missing supplemental clips')
   clips=json.loads(match[1]);assets.append((audio/f'words-{number}.json',json.dumps(clips,ensure_ascii=False,separators=(',',':'))))
   text=text[:match.start()]+text[match.end():]
   text=text.replace("const XC=JSON.parse(document.getElementById('x-clips').textContent||'{}');",'const XC={};')
   needle="bufs={lesson:await dec(b64('a-lesson')),vocab:await dec(b64('a-vocab'))};"
   replacement=f"""const get=async u=>{{const r=await fetch(u);if(!r.ok)throw new Error(u);return r}};
    const mp3=async u=>new Uint8Array(await (await get(u)).arrayBuffer());
    const [a,v,x]=await Promise.all([mp3('audio/lesson-{number}.mp3'),mp3('audio/vocab-{number}.mp3'),get('audio/words-{number}.json').then(r=>r.json())]);
    Object.assign(XC,x);
    bufs={{lesson:await dec(a),vocab:await dec(v)}};"""
   if needle not in text:raise ValueError(f'{path.name}: unexpected reader format')
   text=text.replace(needle,replacement)
   text=text.replace("a.src=URL.createObjectURL(new Blob([b64('a-lesson')],{type:'audio/mpeg'}))",f"a.src='audio/lesson-{number}.mp3'")
   text=text.replace("bufs.ok=true;say('');document.body.classList.add('audio-ready');\n  })();", "bufs.ok=true;say('');document.body.classList.add('audio-ready');\n  })().catch(e=>{loading=null;say('录音载入失败，请再点一次');throw e});")
   text=text.replace('\nready();','\nready().catch(()=>{});')
   # The offline pages carry their own copy of the back button; always publish the current one.
   text=re.sub(r'<style>\s*#jp-back\{.*?</script>\s*','',text,flags=re.S)
   text=text.replace('</body>',back+'</body>')
   header=re.search(r'<h1[^>]*>(.*?)</h1>',text,re.S)[1]
   title=re.sub(r'<small>.*?</small>|<rt>.*?</rt>','',header,flags=re.S)
   titles.append((int(number),html.unescape(re.sub('<[^>]+>','',title)).strip()))
  # The website is organised by language, not by textbook (the source credit in the footer stays).
  text=re.sub(r'<title>(.*?)(?: · 标准日本语初级上册|标准日本语 初级上册 · 听读)</title>',lambda m:f"<title>{m[1] or '听读目录'} · Japanese · Emma Notes</title>",text,count=1)
  text=text.replace('新版中日交流标准日本语 · 第2版 · 初级上册','Japanese · 初级',1).replace('随书原版录音','原版录音')
  text=re.sub(r' · 课本第\d+—\d+页','',text,count=1).replace('课后练习「将下面的句子译成日语」','翻译练习「将下面的句子译成日语」',1)
  if '<header class="top">' in text:
   text=text.replace('<header class="top">',f'<header class="top"><a href="{base}/japanese/">Emma Notes · Japanese</a>',1)
  else:
   text=text.replace('<body class="idx">',f'<body class="idx"><header class="top"><a href="{base}/japanese/">Emma Notes · Japanese</a><a href="{base}/">网站首页</a></header>',1)
  text=text.replace('<a href="index.html">目录</a>','<a href="index.html">课程目录</a>',1)
  if '</head>' not in text:raise ValueError(f'{path.name}: missing </head>')
  # The source styles every link in the list as a full-width row; keep 翻译题 a small button.
  if path.name=='index.html':text=text.replace('</head>',INDEX_STYLE+'</head>',1)
  text=text.replace('</head>',ANALYTICS+'</head>',1)
  # Hash the generated page, so style or timing changes also reload an open preview.
  digest=hashlib.sha256(text.encode('utf-8')).hexdigest()
  refresh="""<script>
(()=>{if(!['localhost','127.0.0.1','[::1]'].includes(location.hostname)||!location.port)return;
const name=__NAME__,baseline=__HASH__;
setInterval(async()=>{try{const response=await fetch('import-manifest.json',{cache:'no-store'});if(!response.ok)return;const manifest=await response.json();const hash=manifest.pages?.[name];if(hash&&hash!==baseline)location.reload();}catch{}},1500);
})();</script>""".replace('__NAME__',json.dumps(path.name)).replace('__HASH__',json.dumps(digest))
  text=text.replace('</body>',refresh+'</body>')
  for dest,data in assets:write_changed(dest,data)
  write_changed(output/path.name,text)
  manifest['pages'][path.name]=digest
 assert len(titles)==24 and len(list(output.glob('translate-*.html')))==24
 if args.translation_data:
  target=repo/'content'/COURSE;target.mkdir(parents=True,exist_ok=True)
  for name in ['questions.txt','answers.txt']:write_changed(target/name,(args.translation_data/name).read_bytes())
  questions=[line.split('|',2) for line in (target/'questions.txt').read_text().splitlines() if line.strip() and not line.startswith('#')]
  assert len(questions)==72
  for lesson,_,question in questions:
   page=(output/f'translate-{int(lesson):02d}.html').read_text()
   assert question in html.unescape(re.sub('<[^>]*>','',page)),(lesson,question)
 write_changed(repo/'docs/.vuepress/japanese-units.json',unit_data(titles,(output/'index.html').read_text()))
 write_changed(output/'import-manifest.json',json.dumps(manifest,ensure_ascii=False,indent=2))
 print('Imported 24 readers, 24 translation pages and 48 unchanged original audio tracks.')

if __name__=='__main__':main()
