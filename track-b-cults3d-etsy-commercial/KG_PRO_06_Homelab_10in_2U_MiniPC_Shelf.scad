// KlickGrid Parametric 3D Customizer — KG_PRO_06_Homelab_10in_2U_MiniPC_Shelf
// Print Settings: 0.20mm layer height, 15% gyroid infill, PLA/PETG, NO supports needed.
/* [Dimensions (mm)] */
width_mm = 254.0;
depth_mm = 185.0;
height_mm = 88.9;
wall_mm = 2.0;
base_mm = 4.8;
dividers = 0;

module klickgrid_bin() {
  difference() {
    cube([width_mm, depth_mm, height_mm]);
    translate([wall_mm, wall_mm, base_mm])
      cube([width_mm - 2*wall_mm, depth_mm - 2*wall_mm, height_mm]);
  }
  if (dividers > 0) {
    step = (width_mm - 2*wall_mm) / (dividers + 1);
    for (i = [1:dividers]) {
      translate([wall_mm + i*step - wall_mm/2, wall_mm, base_mm])
        cube([wall_mm, depth_mm - 2*wall_mm, height_mm - base_mm - 2]);
    }
  }
}

klickgrid_bin();
