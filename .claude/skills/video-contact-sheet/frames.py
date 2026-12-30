"""Generate up to twelve local stills plus a contact sheet."""
import sys, subprocess, math
from pathlib import Path
from PIL import Image, ImageDraw

def make(source,folder,*seconds):
    video=Path(source).resolve(strict=True)
    if video.suffix.lower() not in ('.mp4','.mov') or not video.is_file():
        raise ValueError('Local MP4 or MOV required')
    points=list(map(float,seconds))
    if not 1<=len(points)<=12 or not all(0<=t<86400 for t in points):
        raise ValueError('Use 1 to 12 seconds values under one day')
    out=Path(folder).absolute()
    out.mkdir()
    sheet=Image.new('RGB',(1260,280*math.ceil(len(points)/3)),'#122234')
    for i,t in enumerate(points):
        stem=f'{i+1:02d}-{t:.3f}s.png'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-ss',str(t),'-protocol_whitelist','file',
                        '-f','mov','-i',str(video),'-map','0:V:0','-frames:v','1','-update','1',
                        str(out/stem)],timeout=90,check=True)
        if not (out/stem).exists(): raise ValueError('Time outside video. Discard partial set.')
        with Image.open(out/stem) as frame:
            frame.thumbnail((396,224))
            x,y=i%3*420,i//3*280
            sheet.paste(frame,(x+210-frame.width//2,y+124-frame.height//2))
            ImageDraw.Draw(sheet).text((x+15,y+241),stem,fill='white')
    sheet.save(out/'contact.png')
if __name__=='__main__':
    make(*sys.argv[1:])
