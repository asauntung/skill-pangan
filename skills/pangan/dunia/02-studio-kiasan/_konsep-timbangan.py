"""Dunia 02 /pangan — STUDIO KIASAN: gagasan perdebatan dijelaskan dengan benda kiasan berat di studio terang (cyclorama,
softbox); benda bergerak dengan fisika teredam (jatuh, miring, berayun berat), kamera mengitari pelan dari sudut rendah.
Pilot 26-PN 54,0–101,5 dtk: TIMBANGAN tafsir Pasal 9 — piring kiri bacaan jaksa (92 : 8), piring kanan bacaan lain;
setiap ahli = anak timbangan baja berpelat nama yang diturunkan dengan kabel lalu dilepas ke piring pilihannya.
blender -b -P studio.py -- <tex_dir> <out_dir> [still t,t] [pratinjau] [rentang a,b]   (t = detik narasi ASLI)"""
import bpy, math, sys, os
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index('--') + 1:]
TEX, OUT = A[0], A[1]
STILL = [float(x) for x in A[A.index('still') + 1].split(',')] if 'still' in A else None
T0, T1 = 54.0, 101.5
FPS = 30
def fr(t): return round((t - T0) * FPS) + 1

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = FPS; S.frame_start, S.frame_end = 1, fr(T1)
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
W.node_tree.nodes['Background'].inputs[0].default_value = (0.78, 0.78, 0.79, 1)
W.node_tree.nodes['Background'].inputs[1].default_value = 0.35

def _fc(ob):
    ad = getattr(ob, 'animation_data', None)
    if not ad or not ad.action: return []
    out = []
    for ly in ad.action.layers:
        for st in ly.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
def mat(nama, rgb, kasar=0.5, logam=0.0, pancar=None):
    m = bpy.data.materials.new(nama); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = kasar
    b.inputs['Metallic'].default_value = logam
    if pancar: b.inputs['Emission Color'].default_value = (*pancar, 1); b.inputs['Emission Strength'].default_value = 0.0
    return m
def mat_gambar(nama, berkas, kasar=0.4, logam=0.8):
    m = bpy.data.materials.new(nama); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(berkas); i.interpolation = 'Cubic'
    nt.links.new(i.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = kasar; b.inputs['Metallic'].default_value = logam
    return m
def kotak(nama, m, uk, loc, bevel=0.004, induk=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = nama; o.scale = uk
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 3
    o.data.materials.append(m)
    if induk: o.parent = induk; o.matrix_parent_inverse = induk.matrix_world.inverted()
    return o
def silinder(nama, m, r, d, loc, rot=(0, 0, 0), induk=None, sisi=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=sisi)
    o = bpy.context.object; o.name = nama; o.data.materials.append(m)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = min(0.004, r * 0.1); bv.segments = 2
    bpy.ops.object.shade_smooth()
    if induk: o.parent = induk; o.matrix_parent_inverse = induk.matrix_world.inverted()
    return o
def plat(nama, berkas, w, h, loc, rot, induk=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = bpy.context.object; o.name = nama; o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = tuple(math.radians(r) for r in rot)
    o.data.materials.append(mat_gambar(nama, os.path.join(TEX, berkas)))
    if induk: o.parent = induk; o.matrix_parent_inverse = induk.matrix_world.inverted()
    return o

BAJA = mat('baja', (0.62, 0.63, 0.65), 0.28, 1.0)
BAJA_GELAP = mat('baja_gelap', (0.12, 0.12, 0.13), 0.4, 0.9)
KUNINGAN = mat('kuningan', (0.78, 0.58, 0.30), 0.22, 1.0)
LANTAI = mat('cyclo', (0.80, 0.80, 0.81), 0.55)
KABEL = mat('kabel', (0.05, 0.05, 0.05), 0.4, 0.6)

# ---------- studio: lantai melengkung ke dinding (cyclorama) ----------
bpy.ops.mesh.primitive_plane_add(size=1); cy = bpy.context.object
cy.scale = (12, 12, 1); bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=40); bpy.ops.object.mode_set(mode='OBJECT')
for v in cy.data.vertices:
    if v.co.y > 1.5:
        d = v.co.y - 1.5; v.co.z = d * d * 0.35 if d < 3 else 3.15 + (d - 3) * 2.1
cy.data.materials.append(LANTAI); bpy.ops.object.shade_smooth()
# softbox: kunci besar kiri-atas, isi kanan, pinggir belakang
for nama, loc, e, uk in (('kunci', (-2.2, -1.6, 3.2), 900, 2.2), ('isi', (2.6, -2.2, 2.2), 280, 2.5), ('pinggir', (0.6, 2.6, 3.0), 500, 1.6)):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.object; L.name = nama
    L.data.energy = e; L.data.size = uk; L.data.color = (1.0, 0.98, 0.95)
    L.rotation_euler = (Vector((0, 0, 0.9)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

# ---------- timbangan ----------
TP = Vector((0, 0, 1.42))            # poros balok
kotak('alas', BAJA_GELAP, (0.62, 0.36, 0.10), (0, 0, 0.05), bevel=0.012)
kotak('alas2', BAJA_GELAP, (0.42, 0.26, 0.05), (0, 0, 0.125), bevel=0.01)
silinder('tiang', BAJA, 0.035, 1.28, (0, 0, 0.79))
silinder('kepala', KUNINGAN, 0.06, 0.09, (0, 0, TP.z), rot=(math.radians(90), 0, 0))
bpy.ops.object.empty_add(location=TP); BALOK = bpy.context.object; BALOK.name = 'balok'
kotak('balok_baja', KUNINGAN, (1.36, 0.045, 0.06), TP, bevel=0.008, induk=BALOK)
kotak('jarum', KUNINGAN, (0.016, 0.01, 0.32), TP + Vector((0, -0.03, 0.17)), bevel=0.003, induk=BALOK)
PAN = []
for i, sx in enumerate((-1, 1)):
    ujung = TP + Vector((0.66 * sx, 0, 0))
    bpy.ops.object.empty_add(location=ujung); ga = bpy.context.object; ga.name = f'gantungan{i}'
    ga.parent = BALOK; ga.matrix_parent_inverse = BALOK.matrix_world.inverted()
    bpy.ops.object.empty_add(location=ujung); pn = bpy.context.object; pn.name = f'piring{i}'
    # piring tetap tegak: ikuti posisi ujung balok, rotasi tidak diwarisi
    c = pn.constraints.new('COPY_LOCATION'); c.target = ga
    for k, (dx, dy) in enumerate(((0.11, 0), (-0.055, 0.095), (-0.055, -0.095))):
        silinder(f'tali{i}{k}', BAJA, 0.004, 0.62, ujung + Vector((dx * 0.9, dy * 0.9, -0.31)), induk=pn, sisi=8)
    silinder(f'pan{i}', KUNINGAN, 0.24, 0.025, ujung + Vector((0, 0, -0.63)), induk=pn)
    PAN.append(pn)
# pelat ukiran di depan tiang: bacaan jaksa 92 : 8 (menyala/padam) dan bacaan lain
P928 = plat('pelat_928', 'pelat-928.png', 0.30, 0.10, (-0.12, -0.185, 0.06), (90, 0, 0))
plat('pelat_lain', 'pelat-lain.png', 0.30, 0.10, (0.20, -0.185, 0.06), (90, 0, 0))
pm = P928.data.materials[0]; pb = pm.node_tree.nodes['Principled BSDF']; pi = [n for n in pm.node_tree.nodes if n.type == 'TEX_IMAGE'][0]
pm.node_tree.links.new(pi.outputs['Color'], pb.inputs['Emission Color'])
for t, e in ((63.6, 0.0), (64.6, 1.2), (66.4, 0.6), (98.9, 0.6), (99.7, 0.0)):
    pb.inputs['Emission Strength'].default_value = e; pb.inputs['Emission Strength'].keyframe_insert('default_value', frame=fr(t))

# ---------- balok: sudut ditentukan berat (+ = kiri turun), ayunan berat teredam ----------
def kunci_balok(t_turun, dari, ke, periode=1.6, redam=0.25):
    """ayunan teredam satu kali melewati (±8 % sudut beda), lalu tenang"""
    d = ke - dari
    for (dt, f) in ((0.0, 0.0), (0.55, 1.08), (1.15, 0.97), (1.7, 1.01), (2.3, 1.0)):
        BALOK.rotation_euler.y = math.radians(dari + d * f); BALOK.keyframe_insert('rotation_euler', index=1, frame=fr(t_turun + dt))
BALOK.rotation_euler.y = 0; BALOK.keyframe_insert('rotation_euler', index=1, frame=fr(T0))
SUDUT = {'richo': 9.0, 'keping': 6.0, 'romli': 0.0}   # derajat, + = kiri (jaksa) turun
kunci_balok(59.75, 0.0, SUDUT['richo'])
kunci_balok(75.35, SUDUT['richo'], SUDUT['keping'])
kunci_balok(96.6, SUDUT['keping'], SUDUT['romli'])
for fc in _fc(BALOK):
    for k in fc.keyframe_points: k.interpolation = 'SINE'; k.easing = 'EASE_IN_OUT'

# ---------- anak timbangan: blok baja berpelat nama, diturunkan kabel lalu dilepas ----------
def anak(nama, berkas_nama, uk=(0.22, 0.16, 0.18)):
    bpy.ops.object.empty_add(location=(0, 0, 0)); e = bpy.context.object; e.name = nama
    kotak(nama + '_blok', BAJA, uk, (0, 0, uk[2] / 2), bevel=0.012, induk=e)
    silinder(nama + '_kenop', BAJA, 0.028, 0.05, (0, 0, uk[2] + 0.025), induk=e, sisi=32)
    plat(nama + '_nama', berkas_nama, uk[0] * 0.92, uk[2] * 0.62, (0, -uk[1] / 2 - 0.0015, uk[2] * 0.5), (90, 0, 0), induk=e)
    return e, uk
def kabel(nama, e, uk):
    """kabel tipis dari langit-langit ke kenop; ikut anak timbangan sampai dilepas"""
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0035, depth=4.0, location=(0, 0, uk[2] + 0.05 + 2.0), vertices=8)
    k = bpy.context.object; k.name = nama; k.data.materials.append(KABEL)
    k.parent = e; k.matrix_parent_inverse = e.matrix_world.inverted()
    return k
def jalur(o, titik, interp='SINE'):
    for t, p in titik:
        o.location = p; o.keyframe_insert('location', frame=fr(t))
    for fc in _fc(o):
        for kk in fc.keyframe_points: kk.interpolation = interp; kk.easing = 'EASE_IN_OUT'
def lepas(o, kbl, t_lepas, ke_pan, tinggi_pan):
    """kabel naik keluar bingkai, benda jatuh (percepatan, tanpa pantul) ke piring yang sedang miring"""
    o.keyframe_insert('location', frame=fr(t_lepas))
    jatuh = 0.32
    o.location = Vector((ke_pan.x, ke_pan.y, tinggi_pan)); o.keyframe_insert('location', frame=fr(t_lepas + jatuh))
    fcs = [fc for fc in _fc(o) if fc.data_path == 'location']
    for fc in fcs:
        for kk in fc.keyframe_points:
            if abs(kk.co[0] - fr(t_lepas)) < 0.5: kk.interpolation = 'QUAD'; kk.easing = 'EASE_IN'
    kbl.keyframe_insert('location', frame=fr(t_lepas))
    kbl.location.z += 6.0; kbl.keyframe_insert('location', frame=fr(t_lepas + 0.6))
    return t_lepas + jatuh

def ujung_pan(i, sudut):
    """posisi permukaan piring i pada sudut balok (derajat)"""
    a = math.radians(sudut); sx = -1 if i == 0 else 1
    return TP + Vector((0.66 * sx * math.cos(a), 0, -0.66 * sx * math.sin(a))) + Vector((0, 0, -0.63 + 0.0125))
RICHO, uR = anak('richo', 'nama-richo.png')
kR = kabel('kabel_richo', RICHO, uR)
jalur(RICHO, [(54.0, ujung_pan(0, 0) + Vector((0, 0, 1.6))), (58.6, ujung_pan(0, 0) + Vector((0, 0, 0.42)))])
tj = lepas(RICHO, kR, 59.62, ujung_pan(0, 0), ujung_pan(0, 0).z)
# setelah mendarat, anak timbangan ikut piring kiri
c = RICHO.constraints.new('CHILD_OF'); c.target = PAN[0]; c.influence = 0.0
c.keyframe_insert('influence', frame=fr(tj)); c.influence = 1.0; c.keyframe_insert('influence', frame=fr(tj) + 1)
# keping keselamatan: cakram tipis di atas Richo, pindah ke piring kanan pada "diperkenankan"
bpy.ops.object.empty_add(location=(0, 0, 0)); KEP = bpy.context.object; KEP.name = 'keping'
silinder('keping_cakram', KUNINGAN, 0.09, 0.022, (0, 0, 0.011), induk=KEP)
plat('keping_ukir', 'keping.png', 0.15, 0.15, (0, 0, 0.0225), (0, 0, 0), induk=KEP)
diatas = lambda t: None
pk0 = ujung_pan(0, 0) + Vector((0, 0, uR[2] + 0.05))
jalur(KEP, [(54.0, pk0 + Vector((0, 0, 1.6))), (58.6, pk0 + Vector((0, 0, 0.42)))])
lepas(KEP, kabel('kabel_keping', KEP, (0, 0, -0.05)) if False else kR, 59.62, pk0, pk0.z) if False else None
c2 = KEP.constraints.new('CHILD_OF'); c2.target = RICHO; c2.set_inverse_pending = True
# lebih sederhana: keping menempel pada Richo sampai 74.9, lalu dibawa melengkung ke piring kanan
KEP.constraints.remove(c2)
cK = KEP.constraints.new('CHILD_OF'); cK.target = RICHO
KEP.location = (0, 0, uR[2] + 0.05); KEP.keyframe_insert('location', frame=1)
cK.influence = 1.0; cK.keyframe_insert('influence', frame=fr(74.9))
cK.influence = 0.0; cK.keyframe_insert('influence', frame=fr(74.9) + 1)
kanan = ujung_pan(1, SUDUT['richo'])
kiri_atas = ujung_pan(0, SUDUT['richo']) + Vector((0, 0, uR[2] + 0.05))
KEP.keyframe_insert('location', frame=fr(74.9))
KEP.location = kiri_atas; KEP.keyframe_insert('location', frame=fr(74.9) + 1)
KEP.location = (kiri_atas + kanan) / 2 + Vector((0, 0, 0.45)); KEP.keyframe_insert('location', frame=fr(75.15))
KEP.location = kanan; KEP.keyframe_insert('location', frame=fr(75.35))
for fc in _fc(KEP):
    for kk in fc.keyframe_points: kk.interpolation = 'SINE'; kk.easing = 'EASE_IN_OUT'
cK2 = KEP.constraints.new('CHILD_OF'); cK2.target = PAN[1]; cK2.influence = 0.0
cK2.keyframe_insert('influence', frame=fr(75.35)); cK2.influence = 1.0; cK2.keyframe_insert('influence', frame=fr(75.35) + 1)
# tiga anak timbangan lain diturunkan di atas piring kanan
LAIN = []
for j, (nm, berkas) in enumerate((('romli', 'nama-romli.png'), ('dian', 'nama-dian.png'), ('ibnu', 'nama-ibnu.png'))):
    e, uk = anak(nm, berkas); kb = kabel('kabel_' + nm, e, uk)
    atas = ujung_pan(1, SUDUT['keping']) + Vector((-0.30 + 0.30 * j, 0.05, 1.9))
    bawah = ujung_pan(1, SUDUT['keping']) + Vector((-0.30 + 0.30 * j, 0.05, 0.62 + 0.06 * abs(j - 1)))
    jalur(e, [(T0, atas + Vector((0, 0, 1.4))), (82.9, atas + Vector((0, 0, 1.4))), (85.2, bawah)])
    LAIN.append((e, kb, uk))
# Romli: maju ke atas piring kanan lalu dilepas pada "diskresi"
eR, kbR, ukR = LAIN[0]
dekat = ujung_pan(1, SUDUT['keping']) + Vector((0, 0, 0.40))
jalur(eR, [(89.2, LAIN[0][0].location.copy()), (93.8, dekat)])
tjR = lepas(eR, kbR, 96.44, ujung_pan(1, SUDUT['keping']) + Vector((0.07, 0, 0)), ujung_pan(1, SUDUT['keping']).z + 0.023)
cR = eR.constraints.new('CHILD_OF'); cR.target = PAN[1]; cR.influence = 0.0
cR.keyframe_insert('influence', frame=fr(tjR)); cR.influence = 1.0; cR.keyframe_insert('influence', frame=fr(tjR) + 1)

# ---------- kamera: mengitari pelan dari sudut rendah ----------
bpy.ops.object.empty_add(location=(0, 0, 1.0)); TGT = bpy.context.object; TGT.name = 'sasaran'
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM
CAM.data.lens = 40; CAM.data.dof.use_dof = True; CAM.data.dof.focus_object = TGT; CAM.data.dof.aperture_fstop = 4.0
tc = CAM.constraints.new('TRACK_TO'); tc.target = TGT; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
def orbit(sudut, jarak, tinggi):
    a = math.radians(sudut); return Vector((math.sin(a) * jarak, -math.cos(a) * jarak, tinggi))
JALAN = [  # (t, sudut orbit, jarak, tinggi, sasaran)
    (54.0, -18, 4.1, 1.05, (0, 0, 1.15)), (59.4, -12, 3.7, 1.0, (-0.25, 0, 1.0)),
    (60.6, -10, 3.6, 0.95, (-0.25, 0, 0.95)), (63.8, -4, 2.2, 0.55, (-0.12, 0, 0.18)), (66.6, 2, 2.3, 0.55, (-0.12, 0, 0.2)),
    (68.0, 6, 3.6, 1.1, (0.0, 0, 1.0)), (74.5, 12, 3.3, 1.05, (0.15, 0, 0.95)), (76.6, 16, 2.1, 1.25, (0.55, 0, 0.82)),
    (82.4, 20, 2.0, 1.25, (0.6, 0, 0.82)), (83.6, 14, 4.4, 1.35, (0.15, 0, 1.25)), (89.0, 8, 4.0, 1.3, (0.3, 0, 1.2)),
    (95.8, 4, 3.4, 1.05, (0.35, 0, 0.95)), (98.4, -2, 2.3, 0.55, (-0.0, 0, 0.18)), (101.5, -6, 3.9, 1.0, (0, 0, 1.0))]
for t, sd, j, tg, s in JALAN:
    CAM.location = orbit(sd, j, tg); CAM.keyframe_insert('location', frame=fr(t))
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
