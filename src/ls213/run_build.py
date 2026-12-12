import os, sys, build, manifest
os.environ['BODY_CH']=sys.argv[1] if len(sys.argv)>1 else 'paginated'
pdf,last = build.build(manifest.CHAPTERS, manifest.OUTNAME, 3, manifest.FOOT)
print(pdf,'last page',last)
