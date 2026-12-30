"""Fisika sungguhan untuk dunia /pangan (Blender headless). Konsep diadopsi dari github.com/pmndrs/react-three-rapier
(benda bermassa, tabrakan, jatuh, menumpuk — disimulasikan, bukan di-keyframe); mesinnya Bullet + Mantaflow bawaan Blender,
karena semua dunia /pangan dirender di Blender (Rapier sendiri hanya untuk three.js/React di peramban).

Dipakai dari skrip dunia:  sys.path.insert(0, os.path.expanduser('~/.claude/skills/pangan/dunia')); import fisika

1) CAIRAN (Mantaflow FLIP): cairan mengalir, memercik, mengisi wadah.
   dom = fisika.cairan_domain(nama, pusat, ukuran, res, cache, mulai_bingkai, akhir_bingkai, bahan)
   fisika.cairan_wadah(dom, mesh_obj, tebal=0.007)        # dinding tak terlihat; tebal ≥ 2 sel (ukuran/res) supaya tidak bocor
   fisika.cairan_aliran(pusat, jari, kecepatan, [(b0, b1), …]) # keran: aktif pada rentang bingkai
   fisika.panggang(dom)                                       # bake (lewat antrean berat; res 160 ±1 menit untuk ±150 bingkai)
   Domain tampil HANYA di rentang cache (di luar itu disembunyikan otomatis). Dinding wadah = salinan tebal yang disembunyikan.
   ATURAN TERUJI: lantai domain ≤ 1 sel di bawah dasar LUAR wadah (celah 7 mm → ±70 % cairan bocor lewat dasar; 2 mm → utuh).
   Jebakan: wadah terbuka = buang muka atas menurut POSISI verteks (normal bmesh belum dihitung → tutup tertinggal, cairan tumpah);
   isi cache_frame_end SEBELUM cache_frame_start (dipotong ke 250); dinding setipis kaca asli (1,5 mm) bocor; dasar domain TERTUTUP (terbuka kehilangan ±40 % cairan);
   keran ±5 cm di atas bibir wadah (terlalu dekat bibir → cairan menyembur keluar).

2) BENDA KAKU (Bullet): jatuh, menumpuk, terguling, terbelah lalu berhamburan.
   fisika.dunia_kaku(bingkai_awal, bingkai_akhir, substeps=20)
   fisika.kaku(obj, aktif=True, massa=0.2, gesek=0.6, pantul=0.0, bentuk='CONVEX_HULL', mulai_bingkai=None)
   fisika.bakar_kunci(objs, b0, b1)   # hasil simulasi → keyframe biasa (bisa digabung dengan gerak tangan sebelum/sesudahnya)
   Pantul (restitution) bawaan 0: gaya /pangan tanpa pantul; benda berhenti karena gesek + redaman.
"""
import bpy, os

def _mod(o, tipe):
    m = o.modifiers.new('fl', 'FLUID'); m.fluid_type = tipe; return m

def cairan_domain(nama, pusat, ukuran, res, cache, b0, b1, bahan=None, bawah_terbuka=False):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pusat); d = bpy.context.object; d.name = nama
    d.scale = ukuran; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ds = _mod(d, 'DOMAIN').domain_settings
    ds.domain_type = 'LIQUID'; ds.resolution_max = res; ds.use_mesh = True; ds.cache_type = 'ALL'
    ds.cache_directory = cache; ds.cache_frame_end = b1; ds.cache_frame_start = b0   # akhir DULU: start > akhir lama (250) dipotong Blender
    ds.use_collision_border_bottom = not bawah_terbuka   # terbuka = tetes lolos hilang; uji: tertutup menahan lebih banyak cairan
    try: ds.mesh_scale = 2; ds.particle_radius = 1.2
    except Exception: pass
    if bahan: d.data.materials.append(bahan)
    d.hide_render = True; d.keyframe_insert('hide_render', frame=1)
    d.hide_render = False; d.keyframe_insert('hide_render', frame=b0)
    d.hide_render = True; d.keyframe_insert('hide_render', frame=b1 + 1)
    return d

def cairan_wadah(dom, mesh, tebal=0.007, keluar=True):
    """salinan tebal dari bentuk wadah (dinding & dasar) sebagai rintangan; tidak dirender"""
    w = mesh.copy(); w.data = mesh.data.copy(); w.name = mesh.name + '_rintangan'
    bpy.context.collection.objects.link(w); w.modifiers.clear(); w.data.materials.clear()
    sd = w.modifiers.new('tebal', 'SOLIDIFY'); sd.thickness = tebal; sd.offset = 1 if keluar else -1
    m = _mod(w, 'EFFECTOR'); m.effector_settings.effector_type = 'COLLISION'; m.effector_settings.use_plane_init = False
    w.hide_render = True; w.hide_viewport = False
    return w

def cairan_aliran(pusat, jari, kecepatan, rentang):
    bpy.ops.mesh.primitive_cylinder_add(radius=jari, depth=jari * 2.5, location=pusat, vertices=16); f = bpy.context.object
    fs = _mod(f, 'FLOW').flow_settings
    fs.flow_type = 'LIQUID'; fs.flow_behavior = 'INFLOW'; fs.use_initial_velocity = True; fs.velocity_coord = kecepatan
    fs.use_plane_init = False
    fs.use_inflow = False; fs.keyframe_insert('use_inflow', frame=1)
    for a, b in rentang:
        fs.use_inflow = True; fs.keyframe_insert('use_inflow', frame=a)
        fs.use_inflow = False; fs.keyframe_insert('use_inflow', frame=b)
    f.hide_render = True
    return f

def panggang(dom, ulang=False):
    ds = dom.modifiers['fl'].domain_settings
    tanda = os.path.join(ds.cache_directory, 'mesh')
    if not ulang and os.path.isdir(tanda) and len(os.listdir(tanda)) >= ds.cache_frame_end - ds.cache_frame_start:
        return 'cache'
    with bpy.context.temp_override(object=dom, active_object=dom, selected_objects=[dom]):
        bpy.ops.fluid.bake_all()
    return 'baru'

def tinggi_akhir(dom, xs, jari, bingkai):
    """tinggi muka cairan per wadah (x) pada bingkai tertentu — untuk menyambung ke cairan diam sesudah cache"""
    bpy.context.scene.frame_set(bingkai)
    me = dom.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mw = dom.matrix_world; out = []
    for x in xs:
        zs = [(mw @ v.co).z for v in me.vertices if abs((mw @ v.co).x - x) < jari]
        out.append(max(zs) if zs else None)
    return out

# ---------- benda kaku ----------
def dunia_kaku(b0, b1, substeps=20):
    S = bpy.context.scene
    if not S.rigidbody_world: bpy.ops.rigidbody.world_add()
    W = S.rigidbody_world; W.point_cache.frame_start = b0; W.point_cache.frame_end = b1
    W.substeps_per_frame = substeps; W.solver_iterations = 20
    return W

def kaku(o, aktif=True, massa=0.2, gesek=0.6, pantul=0.0, bentuk='CONVEX_HULL', redam=0.2):
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.rigidbody.object_add(type='ACTIVE' if aktif else 'PASSIVE')
    rb = o.rigid_body; rb.collision_shape = bentuk; rb.friction = gesek; rb.restitution = pantul
    rb.linear_damping = redam; rb.angular_damping = redam
    if aktif: rb.mass = massa
    return rb

def bakar_kunci(objs, b0, b1):
    """jalankan simulasi lalu jadikan keyframe (operator bake_to_keyframes butuh viewport → di headless dibaca per bingkai).
    Sesudahnya rigid body dilepas; gerak bisa dilanjutkan dengan keyframe biasa."""
    S = bpy.context.scene; jejak = {o.name: [] for o in objs}
    for f in range(b0, b1 + 1):
        S.frame_set(f)
        for o in objs: jejak[o.name].append(o.matrix_world.copy())
    for o in objs:
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
            bpy.ops.rigidbody.object_remove()
        o.rotation_mode = 'XYZ'
        for i, m in enumerate(jejak[o.name]):
            loc, rot, _ = m.decompose()
            o.location = loc; o.rotation_euler = rot.to_euler('XYZ')
            o.keyframe_insert('location', frame=b0 + i); o.keyframe_insert('rotation_euler', frame=b0 + i)
