#!/usr/bin/env python3
"""Import supplied standalone readers into VuePress public assets without re-encoding audio."""
import argparse,base64,hashlib,html,json,re,shutil,os,tempfile
from pathlib import Path

STYLE="""<style>
.jp-hero { padding: 1.5rem 1.6rem; border: 1px solid var(--vp-c-border, #e2e2e3); border-radius: 18px; background: linear-gradient(135deg, var(--vp-c-bg-alt, #f6f8fa), transparent); }
.jp-page .jp-hero .jp-kicker { margin: 0; font-size: .8125rem; font-weight: 600; letter-spacing: .12em; color: var(--vp-c-accent, #299764); }
.jp-intro { color: var(--vp-c-text-mute, #6a737d); margin: .4rem 0 0; }
.jp-nav { display: flex; flex-wrap: wrap; gap: .5rem; margin: 1.25rem 0 0; }
.jp-page .jp-nav a { padding: .3rem .85rem; border: 1px solid var(--vp-c-border, #e2e2e3); border-radius: 999px; font-size: .875rem; font-weight: 500; line-height: 1.6; text-decoration: none; }
.jp-page .jp-nav a:hover { border-color: var(--vp-c-accent, #299764); }
.jp-page .jp-nav a.jp-primary { background: var(--vp-c-accent, #299764); border-color: var(--vp-c-accent, #299764); color: var(--vp-c-bg, #fff); }
.jp-page h2 { font-size: 1.1rem; border-bottom: 0; }
.jp-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .75rem; margin-top: .75rem; }
.jp-card { display: flex; flex-direction: column; border: 1px solid var(--vp-c-border, #e2e2e3); border-radius: 14px; overflow: hidden; box-shadow: 0 6px 18px -14px rgba(0,0,0,.35); transition: border-color .2s, transform .2s, box-shadow .2s; }
.jp-card:hover, .jp-card:focus-within { border-color: var(--vp-c-accent, #299764); transform: translateY(-2px); box-shadow: 0 12px 24px -16px rgba(0,0,0,.45); }
@media (prefers-reduced-motion: reduce) { .jp-card { transition: none; } }
.jp-page .jp-card a { text-decoration: none; }
.jp-page .jp-card .jp-lesson { flex: 1; display: block; padding: .8rem 1rem .6rem; color: var(--vp-c-text, #2c3e50); }
.jp-num { display: block; font-size: .75rem; font-weight: 600; color: var(--vp-c-accent, #299764); }
.jp-title { display: block; font-family: "Hiragino Mincho ProN", "Yu Mincho", "Songti SC", serif; font-size: 1.1rem; font-weight: 500; line-height: 1.6; }
.jp-page .jp-card .jp-drill { display: block; padding: .45rem 1rem; border-top: 1px dashed var(--vp-c-border, #e2e2e3); font-size: .8125rem; font-weight: 500; }
.jp-page .jp-card .jp-drill:hover { background: var(--vp-c-bg-alt, rgba(127,127,127,.08)); }
@media (max-width: 600px) { .jp-grid { grid-template-columns: minmax(0, 1fr); } }
</style>"""

def render_page(base,titles,index):
 """Build docs/japanese.md, grouping lessons by the units listed in the reader index."""
 titles=dict(titles);nav=[];sections=[]
 for i,(heading,body) in enumerate(re.findall(r'<section class="unit"><h2>(.*?)</h2>(.*?)</section>',index,re.S),1):
  heading=' · '.join(heading.split())
  numbers=[int(n) for n in re.findall(r'href="lesson-(\d+)\.html"',body)]
  cards='\n'.join(f'<div class="jp-card"><a class="jp-lesson" href="{base}/jp/lesson-{n:02d}.html"><span class="jp-num">第 {n} 课</span><span class="jp-title" lang="ja">{html.escape(titles[n])}</span></a><a class="jp-drill" href="{base}/jp/translate-{n:02d}.html" aria-label="第 {n} 课翻译练习">翻译练习 →</a></div>' for n in numbers)
  nav.append(f'<a href="#unit-{i}">第 {i} 单元</a>')
  sections.append(f'<h2 id="unit-{i}">{heading}</h2>\n<div class="jp-grid">\n{cards}\n</div>')
 nav='\n'.join(nav);sections='\n'.join(sections)
 return f"""---
title: 日语复习
sidebar: false
---

# 日语复习

<div class="jp-page">
<div class="jp-hero">
<p class="jp-kicker" lang="ja">標準日本語 · 初級上</p>
<p class="jp-intro">《标准日本语》初级上册，24 课逐句听读与课后翻译练习。<br>点课文标题进入听读（原声、假名注音、中文译文、生词和语法）；翻译练习可逐题显示参考答案。</p>
<nav class="jp-nav" aria-label="单元导航">
<a class="jp-primary" href="{base}/jp/index.html">打开听读目录</a>
{nav}
</nav>
</div>
{sections}
</div>

{STYLE}
"""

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
 """Replace clip boundaries that were checked against the recordings (japanese-source/data/timings.json)."""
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
 output=repo/'docs/.vuepress/public/jp';audio=output/'audio';audio.mkdir(parents=True,exist_ok=True)
 config=(repo/'docs/.vuepress/config.js').read_text();base=re.search(r"base:\s*['\"]([^'\"]+)",config)[1].rstrip('/')
 manifest={'source':args.source.name,'pages':{},'audio':{}}
 timing_file=repo/'japanese-source/data/timings.json'
 overrides=json.loads(timing_file.read_text()) if timing_file.exists() else {}
 back=(repo/'scripts/reader-back.html').read_text()
 # Follow the site's own light/dark switch, falling back to the system setting.
 theme=("<style>"+(repo/'scripts/reader-theme.css').read_text()+"</style><script>(()=>{const q=matchMedia('(prefers-color-scheme: dark)'),"
  "set=()=>{let m;try{m=localStorage.getItem('vuepress-color-scheme')}catch{}"
  "document.documentElement.dataset.theme=m==='dark'||(m!=='light'&&q.matches)?'dark':'light'};set();q.addEventListener('change',set)})()</script>")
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
  if '<header class="top">' in text:
   text=text.replace('<header class="top">','<header class="top"><a href="../japanese.html">Emma Notes · 日语复习</a>',1)
  else:
   text=text.replace('<body class="idx">','<body class="idx"><header class="top"><a href="../japanese.html">Emma Notes · 日语复习</a><a href="../">网站首页</a></header>',1)
  text=text.replace('<a href="index.html">目录</a>','<a href="index.html">课程目录</a>',1)
  if '</head>' not in text:raise ValueError(f'{path.name}: missing </head>')
  text=text.replace('</head>',theme+'</head>',1)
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
  target=repo/'japanese-source/data';target.mkdir(parents=True,exist_ok=True)
  for name in ['questions.txt','answers.txt']:write_changed(target/name,(args.translation_data/name).read_bytes())
  questions=[line.split('|',2) for line in (target/'questions.txt').read_text().splitlines() if line.strip() and not line.startswith('#')]
  assert len(questions)==72
  for lesson,_,question in questions:
   page=(output/f'translate-{int(lesson):02d}.html').read_text()
   assert question in html.unescape(re.sub('<[^>]*>','',page)),(lesson,question)
 write_changed(repo/'docs/japanese.md',render_page(base,titles,(output/'index.html').read_text()))
 write_changed(output/'import-manifest.json',json.dumps(manifest,ensure_ascii=False,indent=2))
 print('Imported 24 readers, 24 translation pages and 48 unchanged original audio tracks.')

if __name__=='__main__':main()
