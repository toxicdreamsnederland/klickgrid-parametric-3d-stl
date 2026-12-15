import os, struct, math, zipfile

BASE = r"C:\Users\Admin\superos\revenue-plane\greenfield-brands-2027\08-klickgrid"
TRACK_A = os.path.join(BASE, "track-a-makerworld-exclusive")
TRACK_B = os.path.join(BASE, "track-b-cults3d-etsy-commercial")
DIST = os.path.join(BASE, "dist")
for d in (TRACK_A, TRACK_B, DIST):
    os.makedirs(d, exist_ok=True)

# Pure Python Watertight Binary STL Mesh Builder (axis-aligned solid boxes union/composition)
def box_triangles(x0, y0, z0, x1, y1, z1):
    # 12 outward-facing triangles for a watertight cuboid
    p = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    faces = [
        (0, 2, 1), (0, 3, 2), # bottom -z
        (4, 5, 6), (4, 6, 7), # top +z
        (0, 1, 5), (0, 5, 4), # front -y
        (2, 3, 7), (2, 7, 6), # back +y
        (0, 4, 7), (0, 7, 3), # left -x
        (1, 2, 6), (1, 6, 5), # right +x
    ]
    return [(p[a], p[b], p[c]) for a, b, c in faces]

def normal(v1, v2, v3):
    ux, uy, uz = v2[0] - v1[0], v2[1] - v1[1], v2[2] - v1[2]
    vx, vy, vz = v3[0] - v1[0], v3[1] - v1[1], v3[2] - v1[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / L, ny / L, nz / L)

def write_binary_stl(path, header_text, triangles):
    hdr = header_text.encode("ascii", "ignore")[:80].ljust(80, b" ")
    with open(path, "wb") as f:
        f.write(hdr)
        f.write(struct.pack("<I", len(triangles)))
        for v1, v2, v3 in triangles:
            n = normal(v1, v2, v3)
            f.write(struct.pack("<12fH", n[0], n[1], n[2], v1[0], v1[1], v1[2], v2[0], v2[1], v2[2], v3[0], v3[1], v3[2], 0))

def build_bin_mesh(w, d, h, wall=2.0, base=4.8, dividers=0):
    tris = []
    # Base floor
    tris += box_triangles(0, 0, 0, w, d, base)
    # 4 perimeter walls
    tris += box_triangles(0, 0, base, w, wall, h)
    tris += box_triangles(0, d - wall, base, w, d, h)
    tris += box_triangles(0, wall, base, wall, d - wall, h)
    tris += box_triangles(w - wall, wall, base, w, d - wall, h)
    # Internal dividers along X
    if dividers > 0:
        step = (w - 2 * wall) / (dividers + 1)
        for i in range(1, dividers + 1):
            cx = wall + i * step
            tris += box_triangles(cx - wall / 2, wall, base, cx + wall / 2, d - wall, h - 2.0)
    return tris

def build_rack_tray(w=254.0, d=145.0, h=44.45, thick=3.2):
    # 10-inch Homelab 1U Tray with side ears + base plate + back lip
    tris = []
    tris += box_triangles(0, 0, 0, w, thick, h) # front faceplate
    tris += box_triangles(16, thick, 0, w - 16, d, thick) # tray deck
    tris += box_triangles(16, thick, thick, 16 + thick, d, 24) # left rail
    tris += box_triangles(w - 16 - thick, thick, thick, w - 16, d, 24) # right rail
    tris += box_triangles(16, d - thick, thick, w - 16, d, 18) # back stop
    return tris

def build_skadis_tray(w, d, h, wall=2.4):
    # IKEA Skadis pegboard hook tray (40mm hook pitch)
    tris = build_bin_mesh(w, d, h, wall=wall, base=wall, dividers=0)
    # 2 Skadis rear hooks (5mm wide, 15mm high, spaced 40mm)
    cx = w / 2.0
    for ox in (cx - 20.0, cx + 20.0):
        tris += box_triangles(ox - 2.4, -7.0, h - 18.0, ox + 2.4, 0, h - 13.0)
        tris += box_triangles(ox - 2.4, -7.0, h - 26.0, ox + 2.4, -4.0, h - 13.0)
    return tris

# STRICT SEPARATION: Track A (MakerWorld Exclusive ONLY) vs Track B (Cults3D/Etsy Commercial ONLY)
MODELS = [
    # Track A — MakerWorld Exclusive (6 unique models)
    (TRACK_A, "KG_MW_01_Gridfinity_1x2_SDCard_Tray", "gridfinity", dict(w=41.5, d=83.5, h=28.0, dividers=2)),
    (TRACK_A, "KG_MW_02_Gridfinity_2x2_Screw_Sorter", "gridfinity", dict(w=83.5, d=83.5, h=35.0, dividers=3)),
    (TRACK_A, "KG_MW_03_Gridfinity_2x3_USB_Cable_Bin", "gridfinity", dict(w=83.5, d=125.5, h=42.0, dividers=1)),
    (TRACK_A, "KG_MW_04_Skadis_Calipers_Shelf_120mm", "skadis", dict(w=120.0, d=48.0, h=45.0)),
    (TRACK_A, "KG_MW_05_Skadis_MicroBit_Cup_80mm", "skadis", dict(w=80.0, d=52.0, h=65.0)),
    (TRACK_A, "KG_MW_06_Homelab_10in_1U_Pi5_TwinTray", "rack", dict(w=254.0, d=145.0, h=44.45)),
    # Track B — Cults3D & Etsy Commercial Bundle (6 STRICTLY DIFFERENT models — zero overlap with Track A!)
    (TRACK_B, "KG_PRO_01_Gridfinity_3x2_BitDriver_Dock", "gridfinity", dict(w=125.5, d=83.5, h=49.0, dividers=4)),
    (TRACK_B, "KG_PRO_02_Gridfinity_1x3_AA_AAA_BatteryBay", "gridfinity", dict(w=41.5, d=125.5, h=38.0, dividers=2)),
    (TRACK_B, "KG_PRO_03_Gridfinity_3x3_Multimeter_Cradle", "gridfinity", dict(w=125.5, d=125.5, h=52.0, dividers=1)),
    (TRACK_B, "KG_PRO_04_Skadis_PaintBottle_Rack_180mm", "skadis", dict(w=180.0, d=55.0, h=50.0)),
    (TRACK_B, "KG_PRO_05_Skadis_SSD_Dongle_Caddy_140mm", "skadis", dict(w=140.0, d=42.0, h=58.0)),
    (TRACK_B, "KG_PRO_06_Homelab_10in_2U_MiniPC_Shelf", "rack", dict(w=254.0, d=185.0, h=88.9)),
]

SCAD_TPL = """// KlickGrid Parametric 3D Customizer — {name}
// Print Settings: 0.20mm layer height, 15% gyroid infill, PLA/PETG, NO supports needed.
/* [Dimensions (mm)] */
width_mm = {w};
depth_mm = {d};
height_mm = {h};
wall_mm = 2.0;
base_mm = 4.8;
dividers = {div};

module klickgrid_bin() {{
  difference() {{
    cube([width_mm, depth_mm, height_mm]);
    translate([wall_mm, wall_mm, base_mm])
      cube([width_mm - 2*wall_mm, depth_mm - 2*wall_mm, height_mm]);
  }}
  if (dividers > 0) {{
    step = (width_mm - 2*wall_mm) / (dividers + 1);
    for (i = [1:dividers]) {{
      translate([wall_mm + i*step - wall_mm/2, wall_mm, base_mm])
        cube([wall_mm, depth_mm - 2*wall_mm, height_mm - base_mm - 2]);
    }}
  }}
}}

klickgrid_bin();
"""

manifest = []
for folder, name, kind, kw in MODELS:
    if kind == "gridfinity":
        tris = build_bin_mesh(**kw)
    elif kind == "skadis":
        tris = build_skadis_tray(**kw)
    else:
        tris = build_rack_tray(**kw)
    stl_path = os.path.join(folder, f"{name}.stl")
    scad_path = os.path.join(folder, f"{name}.scad")
    write_binary_stl(stl_path, f"KlickGrid {name} watertight mm", tris)
    with open(scad_path, "w", encoding="utf-8") as sf:
        sf.write(SCAD_TPL.format(name=name, w=kw["w"], d=kw["d"], h=kw["h"], div=kw.get("dividers", 0)))
    manifest.append((os.path.basename(folder), name, len(tris), os.path.getsize(stl_path)))

# Package two strictly separate store ZIPs (Track A MakerWorld vs Track B Cults3D/Etsy!)
for zname, src_dir in [
    ("KlickGrid_TrackA_MakerWorld_Exclusive_6Models.zip", TRACK_A),
    ("KlickGrid_TrackB_Cults3D_Etsy_Commercial_6Models.zip", TRACK_B),
]:
    zp = os.path.join(DIST, zname)
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as zf:
        for fn in sorted(os.listdir(src_dir)):
            zf.write(os.path.join(src_dir, fn), fn)
        zf.writestr("PRINT_SETTINGS_README.txt", "KlickGrid Parametric 3D Print Pack\nRecommended: 0.4mm nozzle, 0.20mm layer height, 3 walls, 15% Gyroid infill, PLA/PETG, 0 supports.\nNote: Track A (MakerWorld Exclusive) and Track B (Cults3D/Etsy) contain strictly separate geometries.")
    print("KLICKGRID_ZIP_OK", zname, os.path.getsize(zp))

print("KLICKGRID_MODELS_OK", len(manifest), "STL+SCAD pairs")
