import csv,pathlib,subprocess,html,unicodedata,tempfile,time,shutil
import sys; sys.stdout.reconfigure(encoding="utf-8",errors="replace")
R=pathlib.Path(__file__).resolve().parent  # 수도.csv, pic 폴더가 있는 곳
S=pathlib.Path(tempfile.gettempdir())/'capital_pdf'; S.mkdir(exist_ok=True)  # 중간 파일
key=lambda s:unicodedata.normalize('NFC',s).replace(' ','')
def idx(d): return {key(p.stem):p for p in (R/'pic'/d).glob('*.png')}
F,L,T=idx('국기'),idx('명소 그림'),idx('특징 그림')
ALIAS={'콩고':'콩고민주공화국'}  # 수도가 킨샤사
rows=[[c.strip() for c in r] for r in csv.reader(open(R/'수도.csv',encoding='utf-8-sig')) if r]
used=set(); trs=[]
for i,(n,c) in enumerate(rows,1):
    k=key(ALIAS.get(n,n)); ps=[F[k],L[k+'_'+key(c)],T[k]]; used.add(k)
    im=[f'<img src="{p.as_uri()}">' for p in ps]
    w=lambda t:' '.join(f'<span>{html.escape(x)}</span>' for x in t.split())
    trs.append(f'<div class="r b{(i-1)%5}"><div class=f>{im[0]}</div><div class=l>{im[1]}</div><div class="c">{w(n)}</div><div class="c cap">{w(c)}</div><div class=t>{im[2]}</div></div>')
print(len(rows),'rows; unused:',set(F)-used)
N=10; pages=[trs[i:i+N] for i in range(0,len(trs),N)]
body=''.join(f'<section>{"".join(p)}<footer>{i}</footer></section>' for i,p in enumerate(pages,1))
css='''@page{size:A4 portrait;margin:0}*{box-sizing:border-box}body{margin:0;font-family:"NanumMyeongjo","Nanum Myeongjo","Batang",serif;color:#26242e;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{width:210mm;height:296.5mm;padding:6mm 8mm 0;break-after:page;overflow:hidden}section:last-child{break-after:auto}
.r{display:grid;grid-template-columns:25mm 39mm 47mm 47mm 22mm;column-gap:2mm;align-items:center;height:26.6mm;margin-bottom:1.5mm;padding:0 3mm;border-radius:3mm}
.b0{background:#fde8e1}.b1{background:#e2eefb}.b2{background:#fdf3cf}.b3{background:#e2f3e4}.b4{background:#ece5f7}
img{display:block;margin:auto}.f img{height:17mm;background:#fff;border:.2mm solid #aaa}.l img{height:24mm;border-radius:1.5mm}.t img{height:22mm}
.c{font-size:27pt;font-weight:800;text-align:center;line-height:1.15;min-width:0}.c span{white-space:nowrap}.cap{color:#b8431d}
footer{display:flex;align-items:center;justify-content:center;width:8mm;height:5.2mm;margin:0 auto;background:#e8e8e8;border-radius:1.8mm;font:700 8pt/1 "Malgun Gothic",sans-serif;color:#26242e}'''
js='''document.fonts.ready.then(()=>{for(const e of document.querySelectorAll(".c")){let z=27;while(z>14&&[...e.children].some(x=>x.getBoundingClientRect().width>e.clientWidth)){z-=.5;e.style.fontSize=z+"pt"}}})'''
h=S/'out.html'; h.write_text(f'<!doctype html><html lang=ko><meta charset=utf-8><title>나라와 수도</title><style>{css}</style>{body}<script>{js}</script>',encoding='utf-8')
tmp=S/'out.pdf'; tmp.unlink(missing_ok=True)
subprocess.run(['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','--headless','--disable-gpu',f'--user-data-dir={S/"edge"}','--no-pdf-header-footer',f'--print-to-pdf={tmp}',h.as_uri()],check=True,timeout=110)
# Edge는 종료된 뒤에 파일을 쓰기도 하므로 PDF가 끝까지 저장될 때까지 기다림
for _ in range(120):
    if tmp.exists() and tmp.read_bytes()[-32:].rstrip().endswith(b'%%EOF'): break
    time.sleep(.5)
else: raise SystemExit('PDF 생성 실패')
out=R/'나라와 수도_A4.pdf'; shutil.copyfile(tmp,out); print('완료:',out)
