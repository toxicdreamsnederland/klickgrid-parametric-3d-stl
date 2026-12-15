// KlickGrid Parametric 3D Customizer — KG_PRO_03_Gridfinity_3x3_Multimeter_Cradle
// Print Settings: 0.20mm layer height, 15% gyroid infill, PLA/PETG, NO supports needed.
/* [Dimensions (mm)] */
width_mm = 125.5;
depth_mm = 125.5;
height_mm = 52.0;
wall_mm = 2.0;
base_mm = 4.8;
dividers = 1;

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
