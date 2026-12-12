"""Reflow the existing layout blocks into pages without breaking tables."""
from dataclasses import dataclass
from functools import lru_cache
from math import ceil

TOP, BOTTOM = 63, 804
BODY = BOTTOM-TOP

@dataclass
class Block:
    name: str
    height: float
    args: tuple
    kwargs: dict
    label: str
    original_page: int

    @property
    def after(self):
        return {'head':6,'para':4,'table':7,'definition':7,'example':7,'formula':7,'txt':4}[self.name]


def capture(layout, funcs):
    blocks=[]; label=None; original_page=None; depth=0
    originals={name:layout[name] for name in ('frame','head','para','table','definition','example','formula','txt')}
    def frame(new_label,n,*_,**__):
        nonlocal label, original_page
        label=new_label; original_page=n
        return layout['O'].new_page(width=595,height=842)
    def wrap(name):
        func=originals[name]
        def run(p,y,*args,**kwargs):
            nonlocal depth
            was=depth; depth+=1
            try:
                result=func(p,y,*args,**kwargs)
            finally:
                depth-=1
            if not was:
                trailing={'head':8,'table':8,'definition':9,'example':9,'formula':8,'txt':0}.get(name)
                if name=='para': trailing=kwargs.get('gap',args[2] if len(args)>2 else layout['GAP_BODY'])
                h=result if name=='txt' else result-y-trailing
                if name=='txt':
                    args=(tuple(y),*args)
                blocks.append(Block(name,h,args,kwargs,label,original_page))
            return result
        return run
    try:
        layout['frame']=frame
        for n in originals.keys()-{'frame'}: layout[n]=wrap(n)
        for _,func in sorted(funcs.items()): func()
    finally:
        layout.update(originals)
    return blocks


def partitions(blocks):
    """Minimize page count, then balance clear space, preferring section breaks."""
    n=len(blocks)
    def kept_after_head(j):
        """Height of the content that follows the last heading inside the group."""
        k=j-1; content=0.0
        while k>=0 and blocks[k].name!='head':
            content+=blocks[k].height+(blocks[k].after if k>0 else 0)
            k-=1
        return (k>=0, content)
    def can_break(j):
        if j==n: return True
        if blocks[j-1].name=='head' or blocks[j].name in ('txt'): return False
        if blocks[j-1].name=='txt': return False
        return True
    @lru_cache(None)
    def solve(i):
        if i==n: return 0,0,()
        filled=0; best=(n+1,float('inf'),())
        for j in range(i+1,n+1):
            b=blocks[j-1]; filled+=b.height
            if j>i+1: filled+=blocks[j-2].after
            if filled>BODY: break
            if not can_break(j): continue
            rest,cost,path=solve(j)
            gap=BODY-filled
            # A paragraph or table may continue a section, but prefer new headings.
            penalty=0 if j==n or blocks[j].name=="head" else 300
            has_head,content=kept_after_head(j)
            if j!=n and has_head and content<46: penalty+=10**6  # avoid stranding a heading
            candidate=(rest+1,cost+gap**4/10000+penalty,(j,)+path)
            if candidate<best: best=candidate
        return best
    _,_,ends=solve(0)
    if not ends: raise ValueError('Unable to fit blocks without an orphan heading')
    groups=[]; i=0
    for end in ends: groups.append(blocks[i:end]); i=end
    return groups


def tight_table(layout):
    """Use the original table widths and fonts; size each body row to its text."""
    original=layout['table']; re=layout['re']; f=layout['f']; fdoc=f.open()
    @lru_cache(None)
    def row_height(row,widths,size):
        page=fdoc.new_page(width=595,height=842)
        heights=[]
        for text,width in zip(row,widths):
            rtl=bool(re.search('[\u0600-\u06ff]',text))
            heights.append(layout['txt'](page,(0,0,width-10,120),text,size,'center',layout['ARB'],layout['ink'],rtl=rtl))
        fdoc.delete_page(0)
        return max(16,ceil(max(heights,default=0)+5))
    def run(p,y,headings,rows,widths,heights=None,size=8):
        heights=[row_height(tuple(row),tuple(widths),size) for row in rows]
        return original(p,y,headings,rows,widths,heights,size)
    return run,fdoc


def reflow(layout, funcs):
    output=layout['O']; layout['O']=layout['f'].open()
    original_table=layout['table'];layout['table'],scratch=tight_table(layout)
    try: blocks=capture(layout,funcs)
    finally: layout['O'].close();layout['O']=output
    practical=next(i for i,b in enumerate(blocks) if b.label.startswith('سكشن'))
    groups=partitions(blocks[:practical])+partitions(blocks[practical:])
    # Balance the LS211 boundary between the first two practical sections only.
    # The opening of Query fits on page 15 with its first two paragraphs.
    # The general reflow already keeps the Query opening with its first content block.
    first_pages={}
    for i,group in enumerate(groups,2):
        labels=list(dict.fromkeys(b.label for b in group))
        first=labels[0].split();last=labels[-1].split()
        label=labels[0] if len(labels)==1 else f'{first[0]} {first[1]} / {last[-1]}'
        for block in group:
            if block.name=='head':
                match=layout['re'].match(r'^(?:ال)?(محاضرة|سكشن) (\d+):',block.args[0])
                if match:
                    kind, number=match.groups()
                    first_pages.setdefault(f'{kind} {int(number)}',i+1)
        p=layout['frame'](label,i)
        y=TOP
        for b in group:
            args=list(b.args)
            if b.name=='txt':
                x0,y0,x1,y1=args.pop(0); yparam=(x0,y,x1,y+y1-y0)
            else: yparam=y
            layout[b.name](p,yparam,*args,**b.kwargs)
            y+=b.height+b.after

        print(f'Reflowed {i}: {[b.original_page for b in (group[0],group[-1])]}, body ends at {y-group[-1].after:.1f} pt')
    scratch.close();layout['table']=original_table
    return first_pages
