import typst, sys, time
t=time.time()
try:
    typst.compile(sys.argv[1], output=sys.argv[2], font_paths=['/usr/share/fonts/truetype/liberation'], root=sys.argv[3])
    print('OK', round(time.time()-t), 's')
except typst.TypstError as e:
    print(str(e.diagnostic)[:3000] if getattr(e,'diagnostic',None) else e); sys.exit(1)
