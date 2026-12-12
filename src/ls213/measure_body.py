from pathlib import Path
import subprocess, re, json
p=Path('out/whole_body.html'); s=p.read_text(); js=r'''<script>
document.fonts.ready.then(()=>setTimeout(()=>{
const data=[...document.querySelectorAll('.sheet')].map((p,i)=>{
 const col=p.querySelector('.in').getBoundingClientRect(), f=p.querySelector('#fit'),cs=[...f.children], last=cs.at(-1), bottom=last.getBoundingClientRect().bottom;
 const unsafe=[];const walker=document.createTreeWalker(f,NodeFilter.SHOW_TEXT);while(walker.nextNode()){
  const n=walker.currentNode;if(n.textContent.trim()==='')continue;const range=document.createRange();range.selectNodeContents(n);
  for(const r of range.getClientRects()) if(r.bottom>col.bottom+1||r.left<col.left-2||r.right>col.right+2) {unsafe.push([n.textContent.trim().slice(0,40),Math.round(r.left-col.left),Math.round(r.right-col.right),Math.round(r.bottom-col.bottom)]);break;}
 }
 return {p:i+2,w:+(100*(col.bottom-bottom)/(col.bottom-cs[0].getBoundingClientRect().top)).toFixed(1),over:Math.round(bottom-col.bottom),unsafe,heads:cs.filter(c=>c.classList.contains('h2')||c.classList.contains('h1')||c.classList.contains('h3')).length,orphan:/^h[123]($| )/.test(last.className),gap:getComputedStyle(f).rowGap};
});let e=document.createElement('pre');e.id='metrics';e.textContent=JSON.stringify(data);document.body.appendChild(e);
},350));
</script>'''; dst=p.with_name('measure_body.html'); dst.write_text(s.replace('</body>',js+'</body>'));cmd=['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--virtual-time-budget=12000','--dump-dom','file://'+str(dst.resolve())]; r=subprocess.run(cmd,capture_output=True,check=True);m=re.search(r'<pre id="metrics">(.*?)</pre>',r.stdout.decode(),re.S);print('metric result',bool(m));d=json.loads(m.group(1)); Path('out/measurements.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)); print('range',min(x['w'] for x in d),max(x['w'] for x in d)); print(*[x for x in d if x['w']>20 or x['over']>0 or x['unsafe'] or x['orphan']],sep='\n')
