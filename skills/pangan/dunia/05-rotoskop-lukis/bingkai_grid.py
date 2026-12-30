# bingkai potong 9:16 (sama dengan lukis.py) bergrid 10% untuk menentukan poligon aksen: python3 bingkai_grid.py rencana.json <shot> t1,t2,…
import sys, json, subprocess
from PIL import Image, ImageDraw
R = json.load(open(sys.argv[1])); s = R['shot'][int(sys.argv[2])]; ts = [float(x) for x in sys.argv[3].split(',')]
w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', s['klip']], capture_output=True, text=True).stdout.split(',')[:2])
ch = h / s.get('zoom', 1); cw = min(w, ch * 9 / 16); ch = cw * 16 / 9; x0 = int(min(max(0, s.get('x', .5) * w - cw / 2), w - cw))
tiles = []
for t in ts:
    p = f'/tmp/g{t}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s['mulai'] + t), '-i', s['klip'], '-frames:v', '1', '-vf', f'crop={int(cw)}:{int(ch)}:{x0}:0,scale=270:480', p])
    im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im)
    for k in range(1, 10):
        d.line([(27 * k, 0), (27 * k, 480)], fill=(255, 255, 0), width=1); d.line([(0, 48 * k), (270, 48 * k)], fill=(255, 255, 0), width=1)
    d.text((4, 4), f't={t}', fill=(255, 0, 0)); tiles.append(im)
m = Image.new('RGB', (270 * len(tiles), 480)); [m.paste(im, (270 * i, 0)) for i, im in enumerate(tiles)]; m.save(sys.argv[4] if len(sys.argv) > 4 else 'lihat/grid.jpg')
