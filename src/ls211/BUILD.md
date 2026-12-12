# LS211 source

`spec/all.json` holds most of the Egyptian Arabic text, indexed by the page and block keys used in the layout. Other text, tables, and headings are in `revise.py`, `core.py`, `legacy.py`, and `livecover.py`. The unified cover lives in `cover.html`, with the institute logo in `assets/institute_logo.png`. No prior PDF or other course files are needed to build.

Install `requirements.txt`, Chrome or Chromium, and the Noto Sans Arabic, Noto Naskh Arabic, Noto Kufi Arabic, and Liberation Serif static TTF fonts. The default font path is `/usr/share/fonts/truetype/noto`; set `NOTO_FONT_DIR` to use another directory.

```sh
python -m pip install -r requirements.txt
python revise.py --output LS211.pdf --preview-dir previews
```

After an edit, check all changed page previews for clipping, table breaks, and heading placement. The source includes the page 21 spacing fix.

`compact.py` paginates the original content blocks again, keeps tables together, and keeps a heading with the content after it. It does not change the block text or the cover. Lectures and practical sections start on separate pages; a page can hold the end of one lecture or section and the start of the next.


## فهرس المحتويات C

صفحة ٢ بتتضاف تلقائيًا بعد الغلاف. `compact.reflow()` بيرجع أول صفحة فعلية لكل محاضرة وسكشن، والفهرس بيستخدم الأرقام دي بدل أرقام ثابتة. أرقام صفحات المتن في الفوتر بتتحرك صفحة واحدة عشان الفهرس ياخد صفحة ٢.

## Mixed direction (Arabic + Latin)

`txt()` wraps every multi-word Latin term inside Arabic text in a non-breaking run, so a term like
`Form View` or `Data Dictionary` is never split by the line breaker (which used to move the closing
paren and the full stop into the middle of the term). Terms that are a single word are left as is, and
if a cell is too narrow for the joined term the call falls back to the plain text so nothing overflows.

## TOC page frame

`toc_page()` renders only the shared TOC-C card list and then draws the same `chrome()` frame as every
body page (sand header band, badge, footer with page number, right strip) plus a main heading bar.
