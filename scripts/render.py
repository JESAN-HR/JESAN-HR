"""Render the actual portrait into a looping ASCII terminal GIF; no AI/API needed for rendering."""
import argparse, json, math, os, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / 'profile.json'
ASSETS = ROOT / 'assets'
W,H=1100,565
BG=(0,0,0); PANEL=(0,0,0); INK=(255,255,255); MUTED=(175,175,175); CYAN=(255,255,255); GREEN=(255,255,255); GOLD=(210,210,210)
FONT=os.environ.get('MONO_FONT','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')

def font(n):
    try: return ImageFont.truetype(FONT,n)
    except OSError: return ImageFont.truetype('DejaVuSansMono.ttf',n)

def api(path):
    headers={'Accept':'application/vnd.github+json','User-Agent':'jesan-ascii-profile'}
    if os.getenv('GH_TOKEN'): headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com'+path,headers=headers),timeout=30) as r:
        return json.load(r), r.headers.get('Link','')

def refresh(cfg):
    u=cfg['username']; user,_=api('/users/'+u)
    starred=0; page=1
    while True:
        data,link=api(f'/users/{u}/starred?per_page=100&page={page}')
        starred+=len(data)
        if 'rel="next"' not in link: break
        page+=1
    return dict(public_repos=user['public_repos'], followers=user['followers'], following=user['following'], starred=starred)

def render(cfg):
    src=Image.open(ASSETS/'living-portrait.gif')
    base=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(base)
    d.rounded_rectangle((1,1,W-2,H-2),radius=13,outline=(72,72,72),width=2)
    d.rectangle((3,3,W-4,43),fill=(0,0,0))
    for x,col in [(22,(255,255,255)),(39,(170,170,170)),(56,(102,102,102))]: d.ellipse((x-4,18,x+4,26),fill=col)
    d.text((79,14),'JESAN-HR / PROFILE.README',font=font(13),fill=MUTED)
    d.text((W-20,14),'LIVING ASCII / 05',font=font(13),fill=CYAN,anchor='ra')
    d.rectangle((3,44,529,H-32),fill=(0,0,0)); d.line((530,44,530,H-32),fill=(72,72,72))
    d.text((551,68),'USER PROFILE / 01',font=font(12),fill=MUTED)
    d.text((551,91),'jesan@github',font=font(34),fill=CYAN)
    d.text((551,139),cfg['name'],font=font(18),fill=INK)
    d.text((551,171),'// '+cfg['tagline'],font=font(15),fill=GREEN)
    def line(y,k,v):
        d.text((551,y),k,font=font(14),fill=GOLD);d.text((674,y),':',font=font(14),fill=MUTED);d.text((691,y),str(v),font=font(14),fill=INK)
    line(214,'University',cfg['university']);line(240,'Location',cfg['location']);line(266,'Focus',cfg['focus'])
    d.text((551,308),'// GITHUB TELEMETRY',font=font(13),fill=CYAN);d.line((551,332,1077,332),fill=(72,72,72))
    stats=cfg['stats']
    for j,(label,key) in enumerate([('PUBLIC REPOS','public_repos'),('FOLLOWERS','followers'),('FOLLOWING','following'),('STARRED REPOS','starred')]):
        x=551+(j%2)*265;y=345+(j//2)*66;d.text((x,y),label,font=font(12),fill=MUTED);d.text((x,y+17),str(stats[key]),font=font(26),fill=INK)
    d.text((551,492),'$ keep learning, keep building',font=font(14),fill=GREEN)
    d.line((3,H-32,W-4,H-32),fill=(72,72,72));d.text((16,H-22),'CLICK TO OPEN INTERACTIVE PORTRAIT',font=font(11),fill=MUTED);d.text((W-16,H-22),'GITHUB / SAVED METRICS',font=font(11),fill=MUTED,anchor='ra')
    frames=[]
    for i in range(src.n_frames):
        src.seek(i);im=base.copy();portrait=src.convert('L').convert('RGB');portrait.thumbnail((524,H-78),Image.Resampling.LANCZOS);im.paste(portrait,(3+(527-portrait.width)//2,44+(H-76-portrait.height)//2));dr=ImageDraw.Draw(im);dr.text((15,53),'[ LIVING ASCII ]',font=font(11),fill=MUTED)
        if i%20<11: dr.rectangle((811,492,818,507),fill=GREEN)
        frames.append(im)
    pal=frames[0].quantize(colors=128);frames=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in frames]
    frames[0].save(ASSETS/'terminal.gif',save_all=True,append_images=frames[1:],duration=60,loop=0,optimize=True,disposal=1)
    frames[0].convert('RGB').save(ASSETS/'preview.png')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--refresh',action='store_true');args=parser.parse_args();cfg=json.loads(CFG.read_text())
    if args.refresh:
        cfg['stats']=refresh(cfg);CFG.write_text(json.dumps(cfg,indent=2)+'\n')
    render(cfg)
