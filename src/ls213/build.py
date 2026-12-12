#!/usr/bin/env python3
"""Build LS213 summary: fragment HTML -> full pages -> chrome PDF."""
import os, re, subprocess, sys, json

BUILD = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BUILD, 'out')
os.makedirs(OUT, exist_ok=True)

CSS = open(os.path.join(BUILD, 'style.css'), encoding='utf-8').read()

import re as _re
AR_D = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
def ar_num(html):
    """Latin numerals -> Arabic-Indic (skips digits glued to Latin letters, e.g. LS213)."""
    def conv(m):
        return m.group(0).translate(AR_D).replace(',', '٬').replace('.', '٫')
    rx=r'(?<![A-Za-z0-9])(\d[\d,]*(?:\.\d+)?)(?![A-Za-z])'
    return ''.join(x if x.startswith('<') else _re.sub(rx,conv,x) for x in _re.split(r'(<[^>]*>)', html))


AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
def ar(n): return str(n).translate(AR)

FIT_JS = r"""
(function(){
function fillOne(pg){
  var col=pg.querySelector('.in'), f=pg.querySelector('#fit');
  if(!col||!f) return null;
  var cs=getComputedStyle(col);
  var limit=col.getBoundingClientRect().bottom-parseFloat(cs.paddingBottom);
  function over(){return f.lastElementChild.getBoundingClientRect().bottom-limit;}
  var g0=16;
  f.style.rowGap=g0+'px';
  var meaningful=f.querySelectorAll('.rules,.num,.rt,.box,.jv,.note');
  meaningful.forEach(el=>{el.style.removeProperty('padding-block');el.style.removeProperty('row-gap');});
  var n=f.children.length;
  var o=over();
  if(o>0 && n>1){
    for(var g=13;g>=5&&over()>-1;g--) f.style.rowGap=g+'px';
  }
  var maxBlank=(limit-f.getBoundingClientRect().top)*.18;
  if(-over()>maxBlank){
    for(var step=0;step<26&&-over()>maxBlank;step++){
       f.style.rowGap=(g0+Math.min(step,14))+'px';
       meaningful.forEach(el=>{
         if(el.matches('.rt,.rules,.num'))el.style.rowGap=(5+step*.65)+'px';
         if(el.matches('.box,.jv'))el.style.paddingBlock=(9+step*1.1)+'px';
       });
    }
  }
  return {over:Math.round(over())};
}
function run(){var r=[];document.querySelectorAll('.pg').forEach(function(p){r.push(fillOne(p));});
  document.title='FIT'+JSON.stringify(r);}
run();
if(document.fonts&&document.fonts.ready){document.fonts.ready.then(run);}
window.addEventListener('load',run);
})();
"""

ORN = ('<div class="orn">' + ''.join(
    '<span>محاسبة الشركات</span><i></i><span>الملخص</span><i></i>' for _ in range(9)) + '</div>')

WAVE = ('<svg class="arc" viewBox="0 0 1200 200" preserveAspectRatio="none">'
        '<path d="M0,0 H1200 V52 C1080,44 980,42 900,52 C760,68 640,150 470,158 '
        'C330,164 160,96 0,74 Z" fill="#F3E3D3"/>'
        '<path d="M0,74 C160,96 330,164 470,158 C560,154 610,120 660,104 '
        'C560,150 380,180 240,168 C150,160 60,120 0,108 Z" fill="#F7E9DB" opacity=".9"/>'
        '</svg>')


def page(label, blocks, pn, foot_right, cover=False):
    return f'''<div class="sheet"><div class="pg">
<div class="band"></div>{WAVE}<div class="blobA"></div><div class="blobB"></div><div class="blobC"></div>
{ORN}<div class="edge"></div><div class="rail"></div>
<div class="tab"><div class="a">الملخص</div><div class="b">{label}</div></div>
<div class="header-meta">{foot_right}</div>
<div class="in"><div id="fit">
{blocks}
</div></div>
<div class="foot"><div class="r">{foot_right}</div><div class="l"><span class="pn">{ar(pn)}</span><span class="lb">{label}</span></div></div>
</div></div>'''


def build(chapters, outname, start_page=2, foot_right='LS213 · محاسبة الشركات'):
    pn = start_page
    sheets = []
    for fn, label in chapters:
        path = os.path.join(BUILD, os.environ.get('BODY_CH','ch'), fn + '.html')
        raw = open(path, encoding='utf-8').read()
        parts = [p.strip() for p in raw.split('<!--PAGE-->') if p.strip()]
        for blocks in parts:
            lab = label
            m = re.match(r'^<!--L:(.+?)-->\s*', blocks)
            if m:
                lab = m.group(1).strip()
                blocks = blocks[m.end():]
            blocks = ar_num(blocks)
            sheets.append(page(lab, blocks, pn, foot_right))
            pn += 1
    html = ('<!DOCTYPE html>\n<html dir="rtl" lang="ar"><head><meta charset="utf-8">'
            '<title>LS213 - محاسبة الشركات</title><style>' + CSS + '</style></head><body>\n'
            + '\n'.join(sheets) + '\n<script>' + FIT_JS + '</script></body></html>')
    # guard: balanced divs per page (an unclosed div swallows later pages)
    import re as _r
    for i, blk in enumerate(sheets):
        o = len(_r.findall(r'<div\b', blk)); c = len(_r.findall(r'</div>', blk))
        if o != c:
            raise SystemExit('UNBALANCED divs on sheet %d (%d open / %d close)' % (i + 1, o, c))
    hp = os.path.join(OUT, outname + '.html')
    open(hp, 'w', encoding='utf-8').write(html)
    pdf = os.path.join(OUT, outname + '.pdf')
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                    '--no-pdf-header-footer', '--virtual-time-budget=25000',
                    '--print-to-pdf=' + pdf, 'file://' + hp],
                   check=True, capture_output=True)
    import fitz as _fitz
    got = _fitz.open(pdf).page_count
    if got != len(sheets):
        raise SystemExit('PAGE LOSS: %d sheets but %d pdf pages' % (len(sheets), got))
    return pdf, pn - 1


if __name__ == '__main__':
    import manifest
    pdf, last = build(manifest.CHAPTERS, manifest.OUTNAME, manifest.START, manifest.FOOT)
    print(pdf, 'pages', last)
