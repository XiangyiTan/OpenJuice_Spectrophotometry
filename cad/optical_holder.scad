// OpenJuice transmission holder. All dimensions in mm.
// Choose one part for STL export. Assembly shows the RGB insert in place.
part = "assembly"; // [assembly,holder,rgb_insert,white_insert]
beam_height = 25;  // measured UP from the seated cuvette bottom
cuvette_width = 10; // ruler estimates; width along beam and across beam
cuvette_depth = 10;
pocket_allowance = 0.8; // total added to each outside dimension
aperture_d = 4;

$fn = 80;
floor_t = 3;
beam_z = floor_t + beam_height;
socket_depth = 16;
insert_d = 15;
socket_d = insert_d + 0.5;
left_x = -(cuvette_width + pocket_allowance)/2 - 3 - socket_depth;
right_x = (cuvette_width + pocket_allowance)/2 + 4;
half_width = 15;
top_z = beam_z + 15;
hole_pitch = 20.32;
sensor_gap = 2; // stand-off from wall for sensor-side components
eps = 0.02;

// Axial cylinders grow from x toward the detector on the positive-X side.
module axial(x, y, z, d, length) {
    translate([x,y,z]) rotate([0,90,0]) cylinder(d=d,h=length);
}

module holder() {
    difference() {
        union() {
            translate([left_x,-half_width,0])
                cube([right_x-left_x,2*half_width,top_z]);
            for (y=[-hole_pitch/2,hole_pitch/2], dz=[-hole_pitch/2,hole_pitch/2])
                axial(right_x-eps,y,beam_z+dz,5.8,sensor_gap+eps);
        }
        translate([-(cuvette_width+pocket_allowance)/2,
                   -(cuvette_depth+pocket_allowance)/2,floor_t])
            cube([cuvette_width+pocket_allowance,cuvette_depth+pocket_allowance,top_z]);
        axial(left_x-eps,0,beam_z,socket_d,socket_depth+eps);
        axial(left_x-eps,0,beam_z,aperture_d,right_x-left_x+2*eps);
        // Pilot holes for small self-tapping screws; confirm screw fit on scrap.
        for (y=[-hole_pitch/2,hole_pitch/2], dz=[-hole_pitch/2,hole_pitch/2])
            axial(right_x-4,y,beam_z+dz,2.3,4+sensor_gap+eps);
    }
}

// Print upright on the flange. Feed the LED lens first from the flange side.
// The retaining lip faces the cuvette; leads exit at the rear.
module insert(lens_d, exit_d=aperture_d, body_d=insert_d) {
    flange_t = 2;
    length = socket_depth + flange_t;
    lens_length = lens_d == 10 ? 13 : 8; // white package length is provisional
    difference() {
        union() {
            cylinder(d=19,h=flange_t);
            cylinder(d=body_d,h=length);
        }
        // Relief for the wider moulded base; shoulder locates the LED flange.
        translate([0,0,-eps]) cylinder(d=lens_d+2.5,h=length-1-lens_length+eps);
        translate([0,0,-eps]) cylinder(d=lens_d+0.6,h=length-1+eps);
        // The flange shoulder locates the LED. Open only the front face so a
        // 5 mm source still centres in its own bore behind the wider exit.
        translate([0,0,length-1-eps]) cylinder(d=exit_d,h=1+2*eps);
    }
}

if (part == "holder" || part == "assembly") holder();
if (part == "assembly")
    color("SteelBlue") translate([left_x-2,0,beam_z]) rotate([0,90,0]) insert(10);
if (part == "rgb_insert") insert(10);
if (part == "white_insert") insert(5);
