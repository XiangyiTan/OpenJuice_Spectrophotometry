// OpenJuice instrument assembly, millimetres. F5 for the coloured preview.
explosion = 1; // [0:0.05:1]
// LED flanges sit outside the inlet. Axial offset and pitch are estimates.
led_pitch = 9; // mm between lens centres
led_standoff = 11; // mm from flange base to socket face
show_fasteners = true;
$assembly_only = true;
include <enclosure.scad>

$vpr = [68,0,330];
$vpt = [case_l/2,case_w/2+12*explosion,30+94*explosion];
$vpd = 375+510*explosion;
metal = "Silver";
case_colour = "#516475";
holder_colour = "#586978";

module displaced(offset) { translate(explosion*offset) children(); }

// Reference electronics. Hole patterns and seating planes follow the enclosure.
module breadboard() {
    color("Ivory") difference() {
        cube([breadboard_l,breadboard_w,9]);
        translate([1,breadboard_w/2-1.5,7.8]) cube([breadboard_l-2,3,2]);
    }
    // Contact openings shown as shallow dark pads to keep interactive preview fast.
    for (side=[-1,1]) {
        for (row=[0:4], col=[0:29])
            color("#686D71") translate([4+2.54*col,breadboard_w/2+side*(3.81+row*2.54),9])
                cube([0.95,0.95,0.08]);
        for (rail=[0,1]) color(rail==0?"SteelBlue":"IndianRed")
            translate([3,breadboard_w/2+side*(21+rail*2),9]) cube([breadboard_l-6,0.4,0.08]);
    }
}

module nano() {
    // Local origin is the USB end on the PCB underside.
    color("#147D80") translate([0,-9,0]) cube([45,18,1.6]);
    for (y=[-7.62,7.62]) {
        color("#303940") translate([3,y-1,-3]) cube([38,2,3]);
        for(i=[0:14]) color("Goldenrod") translate([4+i*2.54,y,1.6]) cylinder(d=1.25,h=0.35,$fn=12);
    }
    color(metal) translate([-1,-3.8,1.6]) cube([6,7.6,2.8]);
    color("#28313A") translate([-1.06,-2.9,2.1]) cube([0.12,5.8,1.55]);
    color(metal) translate([21,-5.5,1.6]) cube([14,11,2.2]);
    color("#292F36") translate([10,-2,1.6]) cube([4,4,1]);
}

module oled() {
    color("#205A78") difference() {
        translate([-14,-15,-1.6]) cube([28,30,1.6]);
        for(x=[-12.065,12.065],y=[-13.335,13.335])
            translate([x,y,-2]) cylinder(d=2.2,h=3);
    }
    color("#16242D") translate([-13,-6,0]) cube([26,19,1.8]);
    color("#284958") translate([-11,3.53-5.6,1.8]) cube([22,11.2,0.15]);
}

module cuvette() {
    color([0.58,0.83,0.91,0.75]) difference() {
        translate([-cuvette_w/2,-cuvette_d/2,0]) cube([cuvette_w,cuvette_d,cuvette_h]);
        translate([1-cuvette_w/2,1-cuvette_d/2,1]) cube([cuvette_w-2,cuvette_d-2,cuvette_h]);
    }
}

module led(d) {
    h = d==10 ? 13 : 8;
    color(d==10 ? "LightSkyBlue" : "Ivory") union() {
        cylinder(d=d+1.2,h=1);
        cylinder(d=d,h=h-d/2);
        translate([0,0,h-d/2]) sphere(d=d);
    }
    n = d==10 ? 4 : 2;
    for(i=[0:n-1]) color(metal) translate([(i-(n-1)/2)*1.5,-0.25,-9]) cube([0.5,0.5,9]);
}

// Under-head bearing plane at z=0. Shank points down.
module screw(d,l,flat=false) {
    color(metal) difference() {
        union() {
            translate([0,0,-l]) cylinder(d=d,h=l);
            if(flat) translate([0,0,-1.6]) cylinder(d1=d,d2=6.4,h=1.6);
            else cylinder(d1=1.85*d,d2=1.65*d,h=d*0.54);
        }
        translate([0,0,flat?-0.6:d*0.54-0.55]) cylinder(d=d*0.85,h=1,$fn=6);
    }
}

color(case_colour) base();
translate([board_x,board_y,floor_t]) {
    displaced([24,-31,59]) breadboard();
    displaced([24,-31,83]) translate([0,breadboard_w/2,12]) nano();
}
translate([optic_x,optic_y,floor_t]) rotate([0,0,optics_rotated?180:0]) displaced([0,0,51]) {
    color(holder_colour) optics();
    displaced([0,0,54]) translate([0,0,seat]) cuvette();
    displaced([32,0,0]) {
        sensor_board(pcb_x);
        for(y=[-9.8,6.8]) color("Ivory") translate([pcb_x-3,y,beam-3]) cube([3,3,6]);
        if(show_fasteners) for(y=[-10.16,10.16],z=[-10.16,10.16])
            displaced([11,0,0]) translate([pcb_x+1.6,y,beam+z]) rotate([0,90,0]) screw(2.5,6);
    }
    // Keep the lens pair centred across the 15 mm inlet height.
    // Equal rear planes let both flanges clear the wall of the optical holder.
    for (d=[10,5]) {
        z_offset = d==10 ? -(led_pitch-2.5)/2 : (led_pitch+2.5)/2;
        displaced([-38,0,0]) translate([socket_face-led_standoff,0,beam+z_offset])
            rotate([0,90,0]) led(d);
    }
}
displaced([0,0,178]) translate([0,0,rim_z]) {
    color("#8494A0") panel();
    translate([oled_x,oled_y,-3]) displaced([0,-35,-28]) {
        oled();
        if(show_fasteners) for(x=[-12.065,12.065],y=[-13.335,13.335])
            translate([x,y,-1.6]) displaced([0,0,-5]) rotate([180,0,0]) screw(2,5);
    }
    displaced([0,0,32]) translate([optic_x,optic_y,lid_t]) color(holder_colour) cap();
    if(show_fasteners) at_lid_screws() translate([0,0,lid_t]) displaced([0,0,12]) screw(3,10);
}
if(show_fasteners) translate([base_reference_x,optic_y,0]) at_optic_screws()
    displaced([0,0,-28]) rotate([180,0,0]) screw(3,8,true);
