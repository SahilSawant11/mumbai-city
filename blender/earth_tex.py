# Builds the Earth pictures for the zoom out to space (assets/earth/), see blender/patch_earth.py.
# Inputs (all free to reuse):
#   day, night: NASA Blue Marble and NASA Earth at night, 4096x2048, as shipped in the npm package three-globe (example/img/earth-blue-marble.jpg, earth-night.jpg)
#   coast: Natural Earth 1:10m land (public domain) from the npm package world-atlas (land-10m.json), cut to the region by blender/earth_ne.js
#   data/land.png: this repo's own coastline for the city
# usage: python3 -I blender/earth_tex.py <day.jpg> <night.jpg> <ne.json> <repo folder>
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
DAY, NIGHT, NE, REPO = sys.argv[1:5]
OUT = REPO + '/assets/earth/'
LAT0, LON0 = 18.97, 72.82
HL, HW = 3.2, 3.4                       # region half size in degrees (about 355 x 360 km each way)
la0, la1, lo0, lo1 = LAT0 - HL, LAT0 + HL, LON0 - HW, LON0 + HW

day = Image.open(DAY).convert('RGB'); night = Image.open(NIGHT).convert('RGB')
for img, name in ((day, 'day'), (night, 'night')):
    img.resize((2048, 1024), Image.LANCZOS).save(OUT + name + '.webp', quality=82, method=6)
    img.resize((1024, 512), Image.LANCZOS).save(OUT + name + '-phone.webp', quality=80, method=6)

# land mask for the region, 4x supersampled, from Natural Earth plus the city's own coastline
N = 2048; S = 4; M = N * S
def px(lon, lat): return ((lon - lo0) / (lo1 - lo0) * M, (la1 - lat) / (la1 - la0) * M)
mask = Image.new('L', (M, M), 0); dr = ImageDraw.Draw(mask)
for poly in json.load(open(NE)):
    for k, ring in enumerate(poly):
        dr.polygon([px(x, y) for x, y in ring], fill=255 if k == 0 else 0)
meta = json.load(open(REPO + '/data/md.json'))['meta']
land = np.array(Image.open(REPO + '/data/land.png')) > 127          # row 0 = north edge (z0), 5 m a pixel
KX = 111320 * math.cos(math.radians(LAT0))
def ll(x, z): return LON0 + x / KX, LAT0 - z / 110574
(ax, ay), (bx, by) = px(*ll(meta['x0'], meta['z0'])), px(*ll(meta['x1'], meta['z1']))
ax, ay, bx, by = int(round(ax)), int(round(ay)), int(round(bx)), int(round(by))
city = Image.fromarray((land * 255).astype(np.uint8)).resize((bx - ax, by - ay), Image.LANCZOS)
mask.paste(city, (ax, ay))
mask = mask.resize((N, N), Image.LANCZOS)
m = np.asarray(mask, np.float32) / 255

# colours: the photo is coarse (about 11 px a degree), so fill land and sea colours separately and keep the coast sharp
W, H = day.size
def crop(img):
    x0 = (lo0 + 180) / 360 * W; x1 = (lo1 + 180) / 360 * W; y0 = (90 - la1) / 180 * H; y1 = (90 - la0) / 180 * H
    return img.crop((x0, y0, x1, y1)).resize((N, N), Image.BICUBIC)
src = np.asarray(day, np.float32)
def box(a, r):
    # box blur of a 2-D float array, radius r, edges clamped
    for ax in (0, 1):
        p = np.pad(a, [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)], mode='edge')
        c = np.cumsum(p, axis=ax)
        a = (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return a
def fill(col, wgt, it=7):
    # normalised blur: spread colours from where wgt is 1 into the rest
    c = col * wgt[..., None]; w = wgt.copy(); out = col.copy(); have = wgt > .5
    for r in (2, 4, 8, 16, 32, 64, 128)[:it]:
        ci = np.stack([box(c[..., i], r) for i in range(3)], -1)
        wi = box(w, r)
        est = ci / np.maximum(wi, 1e-4)[..., None]; new = (~have) & (wi > 1e-3)
        out[new] = est[new]; have |= new
    return out
cd = np.asarray(crop(day), np.float32)
# which photo pixels are land: the photo's own land (blurred at the coast), so judge from the sharp mask shrunk a little
land_in = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(121)), np.float32) / 255
sea_in = 1 - np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(121)), np.float32) / 255
landC = fill(cd, (land_in > .5).astype(np.float32)); seaC = fill(cd, (sea_in > .5).astype(np.float32))
img = landC * m[..., None] + seaC * (1 - m[..., None])
reg = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
# alpha would cost a second file on phones, so the land mask rides in no channel: the shader only needs colour
reg.save(OUT + 'region.webp', quality=82, method=6)
reg.resize((1024, 1024), Image.LANCZOS).save(OUT + 'region-phone.webp', quality=80, method=6)
print('done')
