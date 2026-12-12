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
