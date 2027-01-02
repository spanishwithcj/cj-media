import sys,json,base64,subprocess,io
from playwright.sync_api import sync_playwright
d=json.load(open('data.json'));full=len(sys.argv)>1 and sys.argv[1]=='full'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files','--no-sandbox']);g=b.new_page()
    g.on('pageerror',lambda e:print(e));g.goto('file:///home/claude/swc/page.html');T=g.evaluate('d=>init(d)',d)
    if full:
        f=subprocess.Popen('ffmpeg -v error -y -f image2pipe -framerate 30 -c:v mjpeg -i - -i mix.wav -map 0:v -map 1:a -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:v libx264 -crf 18 -preset veryfast -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart tmp.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(round(T*30)):f.stdin.write(base64.b64decode(g.evaluate('t=>grab(t)',i/30)))
        f.stdin.close();print('exit',f.wait())
    else:
        from PIL import Image
        ts=[float(a) for a in sys.argv[1:]];S=Image.new('RGB',(432*5,768*((len(ts)+4)//5)))
        for i,t in enumerate(ts):S.paste(Image.open(io.BytesIO(base64.b64decode(g.evaluate('t=>grab(t)',t)))).resize((432,768)),(i%5*432,i//5*768))
        S.save('chk.jpg',quality=90)
