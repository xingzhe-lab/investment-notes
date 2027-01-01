from misc_topics import topic
import json,re,urllib.parse,random,math,collections
src=open('public/sitemap.xml',encoding='utf8').read()
local={k:v['title'] for k,v in json.load(open('public/static/contentIndex.json',encoding='utf8')).items()}
base='https://xingzhe-lab.github.io/investment-notes/'
rows=[]
for url,date in re.findall(r'<loc>(.*?)</loc>\s*<lastmod>([\d-]+)T',src):
 assert url.startswith(base)
 k=urllib.parse.unquote(url[len(base):])
 if k.endswith('/') or k.startswith('tags/'):continue
 t=local.get(k,k.split('/')[-1].replace('---',' — ').replace('-',' '))
 g=k.split('/')[0]
 c='读书笔记' if '/' not in k and '全文' not in k else '书库' if '/' not in k or '书库' in g else '易学' if g=='易学' else '图文' if '卡片' in g or re.match(r'(微信图片|20\d\d-\d\d-\d\dT)',t,re.I) else '投资' if re.search('股|交易|投资|金融|经济|利弗莫尔|期货|市场|基金|货币|炒作|作手',t) else '杂文'
 t=re.sub(r'^\d+(?=《)|（详细版）','',t)
 if k.startswith(('杂文/word-20261216/','杂文/word-20261227/','杂文/word-20270101/')) and k.count('/')==3:
  rows.append([t,'杂文',date,url[len(base):],k.split('/')[2]])
 elif c in ('投资', '易学'):
  rows.append([t, '杂文', date, url[len(base):], c])
 else:
  rows.append([t,c,date,url[len(base):]] + ([topic(t)] if c=='杂文' else []))
assert rows and len({x[3] for x in rows})==len(rows)
picks=['《股票作手回忆录》读书笔记','一分钟看懂微积分','《原则》深度解读','为什么需要微积分','《巴菲特的投资心法》','你学过的历史教会了你什么','《龙头、价值与赛道》','“上帝”的语言']
rows.sort(key=lambda r:next((i for i,w in enumerate(picks) if w in r[0]),100))
from pathlib import Path
import shutil, zipfile
def add_library(shelf,category,added):
 library = Path("public")/shelf
 library.mkdir(exist_ok=True)
 for pack in sorted(Path(shelf+"-library").glob("*.zip")):
  with zipfile.ZipFile(pack) as archive:
   for item in archive.namelist():
    if not re.fullmatch(r"([0-9a-f]{12}-\d+\.bin|books\.json)", item):
     raise ValueError(item)
    (library/item).write_bytes(archive.read(item))
 reader=Path("scripts/reader.html").read_text(encoding="utf8")
 (library/"index.html").write_text(reader.replace("政史",category).replace("#zhengshi","#"+shelf),encoding="utf8")
 books=json.loads((library/"books.json").read_bytes())
 for code,(title,chapters) in books.items():
  for _,part,_ in chapters:
   assert (library/f"{code}-{part}.bin").is_file()
  rows.append([title,category,added,shelf+"/?"+code,None,len(chapters)])
 print(category,len(books),"books",sum(len(c) for _,c in books.values()),"sections")

add_library("zhengshi","政史","2026-12-16")
add_library("yixue","易学","2026-12-27")

random.seed(22)
art=''
for j,color in enumerate(['#ccd8cb','#afc5b9','#83a79b','#537f75','#28584f']):
 pts=[]
 z=0
 for x in range(0,1001,2):
  z=.91*z+random.uniform(-3,3)
  y=210+35*j-100*math.sin(x/130+j*1.8)-45*math.sin(x/70+j*3)+z+max(0,550-x)*.6
  pts.append(f'{x},{int(y)}')
 art+=f'<polygon fill="{color}" points="0,420 {" ".join(pts)} 1000,420"/>'
print(collections.Counter(x[1] for x in rows),[x[0] for x in rows[:6]])
open('public/index.html','w',encoding='utf8').write(open('scripts/blog.html','r',encoding='utf8').read().replace('ARTWORK',art).replace('DATASET',json.dumps(rows,ensure_ascii=False).replace('<',r'\u003c')))

# Start Quartz's Explorer closed before the first paint. Keep its native toggle.
from pathlib import Path

def collapse_explorer(html):
    return html.replace(
        '<div class="explorer nav-files-container"',
        '<div class="explorer nav-files-container collapsed" aria-expanded="false"',
        1,
    ).replace(
        'desktop-explorer" data-mobile="false" aria-expanded="true"',
        'desktop-explorer" data-mobile="false" aria-expanded="false"',
        1,
    )

# Keep ordinary articles in shelf order. Book readers handle their own chapters.
import hashlib
shelf_rows = [[row[3],row[1],row[4] if row[1]=='杂文' else None] for row in rows if row[1] not in ('政史','易学')]
swipe_code = Path('scripts/shelf-swipe.js').read_text(encoding='utf8')
swipe_code = swipe_code.replace('/*SHELF_ROWS*/[]',json.dumps(shelf_rows,ensure_ascii=False,separators=(',',':')))
swipe_name = 'shelf-swipe-'+hashlib.sha256(swipe_code.encode()).hexdigest()[:12]+'.js'
Path('public',swipe_name).write_text(swipe_code,encoding='utf8')
swipe_tag = f'<script defer data-persist="true" src="/investment-notes/{swipe_name}"></script>'
changed = 0
for page in Path("public").rglob("*.html"):
    original = page.read_text(encoding="utf-8")
    updated = collapse_explorer(original)
    if 'id="quartz-root"' in updated and '</head>' in updated:
        updated = updated.replace('</head>',swipe_tag+'</head>',1)
    if updated != original:
        page.write_text(updated, encoding="utf-8")
        changed += 1
print(f"Explorer initially collapsed on {changed} pages")

# Quartz resolves the imported ../attachments links at the site's root.
import re as _re
asset_dir=Path("public/杂文/word-20261216/attachments")
root_assets=Path("public/attachments")
root_assets.mkdir(exist_ok=True)
for image in asset_dir.iterdir():
 if image.is_file() and _re.fullmatch(r"[a-f0-9]{16}[.](?:jpg|png)",image.name):
  dest=root_assets/image.name
  if dest.exists():
   assert dest.read_bytes()==image.read_bytes()
  else:
   shutil.copyfile(image,dest)
