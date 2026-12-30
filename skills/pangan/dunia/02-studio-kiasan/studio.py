"""Dunia 02 /pangan — STUDIO KIASAN: gagasan dijelaskan dengan benda kiasan berat di studio terang (cyclorama + softbox);
benda bergerak secara fisik (bergeser, terbelah, menyatu), ukiran menyala pada kata kuncinya, kamera mengitari pelan dari sudut rendah.
Pilot 30-PN 0–62,3 dtk: balok baja 622 → angka lengkap → tiga bagian sebanding nilainya → beredar antara JEMAAH dan PENYELENGGARA
→ "di mana kas negara yang berkurang?" brankas KAS NEGARA tertutup.
blender -b -P studio.py -- <tex_dir> <out_dir> [still t,t] [pratinjau] [rentang a,b] [hdri <file.hdr> [kuat]]"""
import bpy, math, sys, os
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:]
TEX, OUT = A[0], A[1]
STILL = [float(x) for x in A[A.index('still') + 1].split(',')] if 'still' in A else None
DUR, FPS = 62.3, 30
def fr(t): return round(t * FPS) + 1

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = FPS; S.frame_start, S.frame_end = 1, fr(DUR)
S.render.engine = 'BLENDER_EEVEE'
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.eevee.taa_render_samples = 48
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.4
if 'pratinjau' in A:
    S.render.resolution_percentage = 50; S.eevee.taa_render_samples = 16; S.render.use_motion_blur = False
S.view_settings.view_transform = 'AgX'
try: S.view_settings.look = 'AgX - Base Contrast'
except Exception: pass
for k in ('use_shadows', 'use_raytracing', 'use_fast_gi'):
    if hasattr(S.eevee, k): setattr(S.eevee, k, True)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True
BG = W.node_tree.nodes['Background']
BG.inputs[0].default_value = (0.80, 0.80, 0.81, 1); BG.inputs[1].default_value = 0.35
if 'hdri' in A:   # opsional: HDRI Poly Haven (CC0, alat/polyhaven.py) HANYA untuk pantulan baja; latar yang terlihat kamera tetap abu
    nt = W.node_tree; et = nt.nodes.new('ShaderNodeTexEnvironment'); et.image = bpy.data.images.load(A[A.index('hdri') + 1])
    b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs[1].default_value = float(A[A.index('hdri') + 2]) if len(A) > A.index('hdri') + 2 and A[A.index('hdri') + 2][0].isdigit() else 0.3
    nt.links.new(et.outputs[0], b2.inputs[0])
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(b2.outputs[0], mx.inputs[1]); nt.links.new(BG.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs['Surface'])

def _fc(ob):
    ad = getattr(ob, 'animation_data', None)
    if not ad or not ad.action: return []
    out = []
    for ly in ad.action.layers:
        for st in ly.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
def halus(ob, interp='QUART'):
    for fc in _fc(ob):
        for k in fc.keyframe_points: k.interpolation = interp; k.easing = 'EASE_IN_OUT'
def mat(nama, rgb, kasar=0.5, logam=0.0):
    m = bpy.data.materials.new(nama); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = kasar; b.inputs['Metallic'].default_value = logam
    return m
def kotak(nama, m, uk, loc, bevel=0.006):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = nama; o.scale = uk
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 3
    o.data.materials.append(m)
    return o
def anak_dari(o, induk):
    o.parent = induk; o.matrix_parent_inverse = induk.matrix_world.inverted()
def ukiran(nama, berkas, w, h, loc, induk=None, rot=(90, 0, 0), warna=(0.06, 0.06, 0.065)):
    """huruf terukir (gelap) yang bisa menyala (emisi hangat); alfa dari tekstur; sapuan kiri→kanan via 'buka' (0..1)"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = bpy.context.object; o.name = nama; o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = tuple(math.radians(r) for r in rot)
    m = bpy.data.materials.new(nama); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(TEX, berkas))
    tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ')
    lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 1.01
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    nt.links.new(tc.outputs['UV'], sx.inputs[0]); nt.links.new(sx.outputs['X'], lt.inputs[0])
    nt.links.new(i.outputs['Alpha'], mu.inputs[0]); nt.links.new(lt.outputs['Value'], mu.inputs[1])
    nt.links.new(mu.outputs['Value'], b.inputs['Alpha'])
    b.inputs['Base Color'].default_value = (*warna, 1); b.inputs['Roughness'].default_value = 0.35; b.inputs['Metallic'].default_value = 0.6
    b.inputs['Emission Color'].default_value = (1.0, 0.80, 0.52, 1); b.inputs['Emission Strength'].default_value = 0.0
    m.surface_render_method = 'BLENDED'
    o.data.materials.append(m)
    if induk: anak_dari(o, induk)
    return o
def nyala(o, titik):
    p = o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for t, v in titik: p.default_value = v; p.keyframe_insert('default_value', frame=fr(t))
def tampak_alfa(o, titik):
    """muncul/hilang lewat ambang 'buka' (0 = tersembunyi, 1.01 = penuh), menyapu kiri→kanan"""
    lt = [n for n in o.data.materials[0].node_tree.nodes if n.type == 'MATH' and n.operation == 'LESS_THAN'][0]
    for t, v in titik: lt.inputs[1].default_value = v; lt.inputs[1].keyframe_insert('default_value', frame=fr(t))

BAJA = mat('baja', (0.60, 0.61, 0.63), 0.30, 1.0)
BAJA_GELAP = mat('baja_gelap', (0.16, 0.17, 0.18), 0.4, 0.9)
BRANKAS = mat('brankas', (0.10, 0.13, 0.12), 0.45, 0.8)
LANTAI = mat('cyclo', (0.80, 0.80, 0.81), 0.55)

# ---------- studio ----------
bpy.ops.mesh.primitive_plane_add(size=1); cy = bpy.context.object
cy.scale = (16, 16, 1); bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=48); bpy.ops.object.mode_set(mode='OBJECT')
for v in cy.data.vertices:
    if v.co.y > 3.5:
        d = v.co.y - 3.5; v.co.z = d * d * 0.3 if d < 3 else 2.7 + (d - 3) * 1.8
cy.data.materials.append(LANTAI); bpy.ops.object.shade_smooth()
LAMPU = []
for nama, loc, e, uk in (('kunci', (-2.6, -2.2, 3.4), 1100, 2.6), ('isi', (2.8, -2.6, 2.4), 380, 2.8), ('pinggir', (0.8, 3.0, 3.2), 600, 1.8)):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.object; L.name = nama
    L.data.energy = e; L.data.size = uk; L.data.color = (1.0, 0.98, 0.95)
    L.rotation_euler = (Vector((0, 0, 0.4)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    LAMPU.append((L, e))
# "di mana kas negara?" — studio meredup, hanya brankas tersorot
for L, e in LAMPU:
    L.data.energy = e; L.data.keyframe_insert('energy', frame=fr(59.4))
    L.data.energy = e * 0.12; L.data.keyframe_insert('energy', frame=fr(60.6))
BG.inputs[1].keyframe_insert('default_value', frame=fr(59.4))
BG.inputs[1].default_value = 0.05; BG.inputs[1].keyframe_insert('default_value', frame=fr(60.6))

# ---------- balok 622 = tiga bagian sebanding nilainya ----------
NILAI = [438.22, 39.95, 143.92]; TOT = sum(NILAI)
PANJANG, TINGGI, DALAM = 1.80, 0.50, 0.42
x = -PANJANG / 2; BAG = []
for i, n in enumerate(NILAI):
    p = PANJANG * n / TOT
    bpy.ops.object.empty_add(location=(x + p / 2, 0, 0)); e = bpy.context.object; e.name = f'bag{i + 1}'
    b = kotak(f'bag{i + 1}_blok', BAJA, (p - 0.002, DALAM, TINGGI), (x + p / 2, 0, TINGGI / 2), bevel=0.004); anak_dari(b, e)
    BAG.append((e, p)); x += p
# ukiran muka depan: "622" lalu angka lengkap (menyapu kiri→kanan saat dibacakan)
bpy.ops.object.empty_add(location=(0, 0, 0)); MUKA = bpy.context.object; MUKA.name = 'muka'
U622 = ukiran('u622', 'muka-622.png', 1.5, 0.675, (0, -DALAM / 2 - 0.002, TINGGI / 2), induk=MUKA)
nyala(U622, [(0, 0.0), (10.2, 0.0), (10.7, 3.0), (11.8, 1.2), (12.4, 0.0)])
tampak_alfa(U622, [(0, 1.01), (12.3, 1.01), (12.8, -0.01)])
pos = [tuple(map(float, l.split())) for l in open(os.path.join(TEX, 'angka-lengkap.txt')).read().split('\n') if l and not l.startswith('lebar')]
LEB = float(open(os.path.join(TEX, 'angka-lengkap.txt')).read().split('lebar ')[1])
ULEN = ukiran('ulengkap', 'angka-lengkap.png', 1.72, 1.72 * 420 / LEB, (0, -DALAM / 2 - 0.002, TINGGI / 2), induk=MUKA)
# sapuan per karakter mengikuti suara (14,6–21,6 dtk), lalu hilang sebelum balok terbelah
kunci = [(0, -0.01), (14.5, -0.01)]
for k, (a, b) in enumerate(pos):
    kunci.append((14.6 + (21.6 - 14.6) * (k + 1) / len(pos), b / LEB + 0.002))
kunci += [(22.3, 1.01), (22.8, -0.01)]
tampak_alfa(ULEN, kunci); nyala(ULEN, [(14.4, 1.4), (21.8, 1.4), (22.6, 0.0)])
# garis sambungan muncul pada "isi angka itulah"
SAMB = []
x = -PANJANG / 2
for i, n in enumerate(NILAI[:-1]):
    x += PANJANG * n / TOT
    s = kotak(f'sambung{i}', mat(f'gelap{i}', (0.02, 0.02, 0.02), 0.5), (0.006, DALAM + 0.004, TINGGI + 0.004), (x, 0, TINGGI / 2), bevel=0)
    s.scale = (1, 1, 0.0001); s.keyframe_insert('scale', frame=fr(22.6)); s.scale = (1, 1, 1); s.keyframe_insert('scale', frame=fr(23.6))
    halus(s); SAMB.append(s)
    s.hide_render = False
    s.keyframe_insert('hide_render', frame=fr(24.9)); s.hide_render = True; s.keyframe_insert('hide_render', frame=fr(25.0))
# berkas cahaya ukur pada "menguji dan menghitung"
bpy.ops.mesh.primitive_plane_add(size=1, location=(-1.0, -DALAM / 2 - 0.03, TINGGI / 2)); SK = bpy.context.object
SK.scale = (0.012, 0.75, 1); SK.rotation_euler = (math.radians(90), 0, 0)
ms = bpy.data.materials.new('pindai'); ms.use_nodes = True; bs = ms.node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = (0.75, 0.9, 1.0, 1); bs.inputs['Emission Strength'].default_value = 18; bs.inputs['Base Color'].default_value = (1, 1, 1, 1)
SK.data.materials.append(ms)
SK.location.x = -1.05; SK.keyframe_insert('location', index=0, frame=fr(5.2))
SK.location.x = 1.05; SK.keyframe_insert('location', index=0, frame=fr(7.0))
SK.location.x = -1.05; SK.keyframe_insert('location', index=0, frame=fr(8.6))
halus(SK, 'SINE')
SK.hide_render = True; SK.keyframe_insert('hide_render', frame=fr(5.1)); SK.hide_render = False; SK.keyframe_insert('hide_render', frame=fr(5.2))
SK.keyframe_insert('hide_render', frame=fr(8.6)); SK.hide_render = True; SK.keyframe_insert('hide_render', frame=fr(8.7))

# label tiap bagian (muncul setelah bagian itu keluar)
for i, (e, p) in enumerate(BAG):
    lb = ukiran(f'label{i + 1}', f'bag{i + 1}.png', max(p, 0.36) * 0.92, max(p, 0.36) * 0.92 / 2, (e.location.x, -DALAM / 2 - 0.003, TINGGI / 2), induk=e)
    tampak_alfa(lb, [(0, -0.01)])
    if i == 1:  # bagian tipis: label menonjol di depannya
        lb.location.y -= 0.05; lb.location.z += 0.42
    BAG[i] = (e, p, lb)
def geser(e, titik):
    for t, xx, yy, rz in titik:
        e.location = (xx, yy, 0); e.rotation_euler.z = math.radians(rz)
        e.keyframe_insert('location', frame=fr(t)); e.keyframe_insert('rotation_euler', index=2, frame=fr(t))
    halus(e)
x0 = [e.location.x for e, p, lb in BAG]
KELUAR = [(25.05, -0.55, 0.45, 62), (35.45, 0.12, -0.50, 0), (42.54, 0.78, 0.10, -28)]
for i, (e, p, lb) in enumerate(BAG):
    t, xx, yy, rz = KELUAR[i]
    geser(e, [(0, x0[i], 0, 0), (t, x0[i], 0, 0), (t + 1.3, xx, yy, rz),
              (51.36, xx, yy, rz), (52.7, x0[i], 0, 0),                       # dijumlahkan: menyatu kembali
              (55.6, x0[i], 0, 0)])
    tampak_alfa(lb, [(t + 1.0, -0.01), (t + 1.8, 1.01), (51.2, 1.01), (51.6, -0.01)])
    nyala(lb, [(t + 1.0, 0.0), (t + 1.6, 1.4), (t + 2.8, 0.0)])
# 622 menyala lagi saat menyatu
tampak_alfa(U622, [(52.6, -0.01), (53.2, 1.01), (55.2, 1.01), (55.6, -0.01)])
nyala(U622, [(52.6, 0.0), (53.2, 1.8), (55.4, 0.0)])
# beredar antara JEMAAH dan PENYELENGGARA: dua alas naik dari lantai, bagian berpindah bolak-balik
ALAS = []
for nama, xx in (('jemaah', -0.92), ('penyelenggara', 0.92)):
    a = kotak('alas_' + nama, BAJA_GELAP, (0.9, 0.7, 0.12), (xx, 0.2, 0.06), bevel=0.01)
    a.location.z = -0.2; a.keyframe_insert('location', index=2, frame=fr(55.1)); a.location.z = 0.06; a.keyframe_insert('location', index=2, frame=fr(55.9)); halus(a)
    t = ukiran('papan_' + nama, nama + '.png', 0.85, 0.17, (xx, 0.2 - 0.352, 0.06), warna=(0.85, 0.82, 0.76))
    t.location.z = -0.2 + 0.0; t.keyframe_insert('location', index=2, frame=fr(55.1)); t.location.z = 0.06; t.keyframe_insert('location', index=2, frame=fr(55.9)); halus(t)
    nyala(t, [(55.6, 0.0), (56.2, 1.2)])
    ALAS.append(a)
# beredar: ketiga balok berputar di lintasan elips yang melewati kedua alas (satu putaran)
C, RX, RY = Vector((0, 0.35, 0)), 0.92, 0.55
for i, (e, p, lb) in enumerate(BAG):
    fase = math.radians(-90 + 120 * i)       # mulai dari depan, berjarak sepertiga putaran
    tt = [(55.6, x0[i], 0.0)]
    for k in range(9):
        a = fase + math.radians(40 * k)
        tt.append((56.0 + 0.36 * k, C.x + RX * math.cos(a) * 0.98, C.y + RY * math.sin(a)))
    for t, xx, yy in tt:
        e.location = (xx, yy, 0); e.keyframe_insert('location', frame=fr(t))
    for fc in _fc(e):
        for kk in fc.keyframe_points:
            if kk.co[0] >= fr(55.6): kk.interpolation = 'BEZIER'; kk.handle_left_type = kk.handle_right_type = 'AUTO_CLAMPED'
# brankas KAS NEGARA: berdiri sendiri, tertutup, tak tersentuh
BX = Vector((2.6, 2.3, 0))
kotak('brankas', BRANKAS, (0.95, 0.75, 1.15), BX + Vector((0, 0, 0.575)), bevel=0.02)
bpy.ops.mesh.primitive_cylinder_add(radius=0.33, depth=0.05, location=BX + Vector((0, -0.39, 0.55)), rotation=(math.radians(90), 0, 0), vertices=64)
pintu = bpy.context.object; pintu.data.materials.append(BAJA_GELAP); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_torus_add(major_radius=0.15, minor_radius=0.014, location=BX + Vector((0, -0.43, 0.55)), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(BAJA)
for k in range(4):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.01, depth=0.3, location=BX + Vector((0, -0.43, 0.55)),
                                        rotation=(math.radians(90), math.radians(45 * k), 0), vertices=12)
    bpy.context.object.data.materials.append(BAJA)
VAULT = [o for o in bpy.data.objects if o.name.startswith(('brankas', 'Cylinder', 'Torus'))]
KAS = ukiran('papan_kas', 'kas.png', 0.8, 0.16, BX + Vector((0, -0.378, 1.0)), warna=(0.85, 0.82, 0.76))
nyala(KAS, [(60.0, 0.0), (60.8, 1.4)])
for o in VAULT + [KAS]:
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1); o.keyframe_insert('hide_render', frame=fr(59.3))
    o.hide_render = False; o.keyframe_insert('hide_render', frame=fr(59.4))
bpy.ops.object.light_add(type='SPOT', location=BX + Vector((-0.6, -1.3, 2.6))); SP = bpy.context.object
SP.data.spot_size = math.radians(34); SP.data.spot_blend = 0.6; SP.data.color = (1.0, 0.95, 0.88)
SP.rotation_euler = (BX + Vector((0, 0, 0.6)) - SP.location).to_track_quat('-Z', 'Y').to_euler()
SP.data.energy = 0; SP.data.keyframe_insert('energy', frame=fr(59.6)); SP.data.energy = 900; SP.data.keyframe_insert('energy', frame=fr(60.6))

# ---------- kamera: mengitari pelan dari sudut rendah ----------
bpy.ops.object.empty_add(location=(0, 0, 0.3)); TGT = bpy.context.object; TGT.name = 'sasaran'
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM
CAM.data.lens = 40; CAM.data.dof.use_dof = True; CAM.data.dof.focus_object = TGT; CAM.data.dof.aperture_fstop = 5.6
tc = CAM.constraints.new('TRACK_TO'); tc.target = TGT; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
def orbit(sd, j, tg, pusat=Vector((0, 0, 0))):
    a = math.radians(sd); return pusat + Vector((math.sin(a) * j, -math.cos(a) * j, tg))
JALAN = [  # (t, sudut, jarak, tinggi, sasaran)
    (0.0, -24, 5.2, 0.55, (0, 0, 0.32)), (3.4, -20, 4.3, 0.5, (0, 0, 0.3)), (4.4, -14, 4.0, 0.62, (0, 0, 0.3)),
    (10.2, -6, 3.5, 0.5, (0, 0, 0.27)), (12.4, -8, 2.2, 0.34, (-0.62, 0, 0.26)), (14.6, -8, 2.2, 0.34, (-0.62, 0, 0.26)),
    (21.6, 8, 2.2, 0.34, (0.62, 0, 0.26)), (22.0, 8, 2.3, 0.36, (0.62, 0, 0.26)),
    (23.2, 6, 3.9, 1.35, (0, 0, 0.2)), (25.0, 8, 4.6, 1.5, (-0.1, 0.1, 0.25)), (34.6, 10, 4.4, 1.4, (-0.3, 0.2, 0.25)),
    (35.8, 4, 3.4, 0.9, (0.1, -0.4, 0.3)), (42.0, 2, 3.3, 0.9, (0.12, -0.4, 0.3)), (43.2, -2, 4.6, 1.3, (0.2, 0.05, 0.25)),
    (50.6, -4, 4.6, 1.3, (0.1, -0.1, 0.25)), (52.4, 0, 3.8, 0.9, (0, 0, 0.3)), (54.8, 0, 3.7, 0.9, (0, 0, 0.3)),
    (56.2, -4, 6.4, 1.9, (0, 0.25, 0.3)), (59.2, -2, 6.2, 1.8, (0, 0.25, 0.3)),
    (61.0, 34, 3.4, 1.0, (BX.x, BX.y, 0.65)), (62.3, 36, 3.2, 0.95, (BX.x, BX.y, 0.62))]
for t, sd, j, tg, s in JALAN:
    pusat = BX if t >= 61.0 else Vector((0, 0, 0))
    CAM.location = orbit(sd, j, tg, pusat); CAM.keyframe_insert('location', frame=fr(t))
    TGT.location = s; TGT.keyframe_insert('location', frame=fr(t))
for ob in (CAM, TGT):
    for fc in _fc(ob):
        for kk in fc.keyframe_points: kk.interpolation = 'BEZIER'; kk.handle_left_type = kk.handle_right_type = 'AUTO_CLAMPED'

# ---------- render ----------
os.makedirs(OUT, exist_ok=True)
S.render.image_settings.file_format = 'PNG'
if STILL:
    for t in STILL:
        S.frame_set(fr(t)); S.render.filepath = os.path.join(OUT, f'still-{t:05.1f}.png')
        bpy.ops.render.render(write_still=True)
else:
    if 'rentang' in A:
        a, b = A[A.index('rentang') + 1].split(','); S.frame_start, S.frame_end = fr(float(a)), fr(float(b))
    S.render.filepath = os.path.join(OUT, 'f_')
    bpy.ops.render.render(animation=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'studio.blend'))
