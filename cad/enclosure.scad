// OpenJuice enclosure, millimetres. Layout shows lid and cap beside the open base.
use <optical_holder.scad>  // reusable 15 mm LED cartridges
part = "layout"; // [layout,open,closed,sensor_detail,path_section,base,lid,optics,cap,rgb_insert,white_insert,pilot_test,cuvette_fit]
breadboard_l = 83;
breadboard_w = 55;
wired_height = 25;
cuvette_w = 10;
cuvette_d = 10;
cuvette_h = 55;
// Revised from feedback on the printed 10.8 mm pocket, independent of body estimate.
pocket_x = 14.8;
pocket_y = 14.8;
beam_d = 15; // LED socket, cuvette walls and receiver inlet
cartridge_d = beam_d - 0.7; // 0.35 mm radial PLA clearance
beam_height = 25; // above cuvette seat
wall = 2.4;
floor_t = 3;
lid_t = 2.8;
pilot_ratio = 0.88; // pilot / nominal outer diameter for thread-forming screws
m3_clearance = 3.5;
eps = 0.04;
$fn = 64;

board_x = wall; // USB end of breadboard bears directly against the inner wall
board_y = 12;
case_l = max(103,board_x+breadboard_l+17);
usb_w = 18;
usb_h = 12;
usb_axis = 9+3+1.6+1.4; // above inner floor: board, header gap, PCB, port half-height
optics_rotated = true; // 180 degrees about the centre of the mounting screws
mount_offsets = [-15,10];
mount_mid_x = (mount_offsets[0]+mount_offsets[1])/2;
base_reference_x = 48;
optic_x = base_reference_x + (optics_rotated ? 2*mount_mid_x : 0);
optic_y = board_y+breadboard_w+31;
case_w = optic_y+25;
seat = 3; // local to optics, on the inner floor
beam = seat+beam_height;
rim_z = floor_t + max(wired_height+12,beam+17);
tube_top = rim_z-floor_t-0.4;
sleeve_x = pocket_x+5;
sleeve_y = pocket_y+5;
socket_face = -sleeve_x/2-19;
sensor_face = sleeve_x/2+9;
pcb_gap = 6; // sensor and Qwiic plugs are on the inward-facing component side
oled_x = case_l-25;
oled_y = board_y+breadboard_w/2;
cap_inner = max(20,max(sleeve_x,sleeve_y)+3);
cap_depth = max(12,floor_t+seat+cuvette_h-(rim_z+lid_t)+5);

module at_lid_screws() {
    for(x=[7,case_l-7],y=[7,case_w-7]) translate([x,y,0]) children();
}
module at_optic_screws() {
    for(x=mount_offsets,y=[-16,16]) translate([x,y,0]) children();
}
module along_x(x,y,z,d,l) {
    translate([x,y,z]) rotate([0,90,0]) cylinder(d=d,h=l);
}
module base() {
    difference() {
        union() {
            difference() {
                cube([case_l,case_w,rim_z]);
                translate([wall,wall,floor_t])
                    cube([case_l-2*wall,case_w-2*wall,rim_z]);
                translate([-eps,board_y+(breadboard_w-usb_w)/2,floor_t+usb_axis-usb_h/2])
                    cube([wall+2*eps,usb_w,usb_h]);
            }
            at_lid_screws() cylinder(d=9,h=rim_z);
            // Short corner guides leave both long sides accessible for fingers.
            for(i=[1],j=[0,1])
                translate([board_x+(i==1?breadboard_l:0)+(i==1?0.6:-0.6),
                           board_y+(j==1?breadboard_w:0)+(j==1?0.6:-0.6),floor_t-eps])
                    mirror_if(i,j) union() {
                        translate([-2,-2,0]) cube([10,2,4]);
                        translate([-2,-2,0]) cube([2,10,4]);
                    }
            for(y=[board_y-2.6,board_y+breadboard_w+0.6])
                translate([board_x,y,floor_t-eps]) cube([9,2,4]);
        }
        at_lid_screws() translate([0,0,rim_z-10]) cylinder(d=3*pilot_ratio,h=11);
        // 90-degree flat heads seat flush. Drive from below into the optics feet.
        translate([base_reference_x,optic_y,0]) at_optic_screws() {
            translate([0,0,-eps]) cylinder(d1=6.4+2*eps,d2=m3_clearance,
                                         h=(6.4-m3_clearance)/2+eps);
            cylinder(d=m3_clearance,h=floor_t+eps);
        }
    }
}
module mirror_if(i,j) {scale([i==1?-1:1,j==1?-1:1,1]) children();}
pcb_x = sensor_face+pcb_gap;
exit_x = sleeve_x/2;
// Qwiic connectors at the lateral edges; header and transistor row above/below.
// The terminal section fits between the two Qwiic connector footprints.
// Loft the inside and outside together to keep an unbroken wall on both sides.
mouth_w = 12.3;
mouth_h = 15.4;
neck_l = 4.3;
receiver_wall = 2;
rib_setback = 2; // leave the PCB components clear behind the screw pads
module receiver_profile(outer) {
    rim = outer ? receiver_wall : 0;
    w = mouth_w+2*rim;
    h = mouth_h+2*rim;
    hull() {
        along_x(exit_x-eps,0,beam,beam_d+2*rim,eps);
        translate([pcb_x-neck_l-eps,-w/2,beam-h/2]) cube([eps,w,h]);
    }
    // Keep the narrow locating rim between the Qwiic connector footprints.
    lip = outer ? 0.7 : 0;
    translate([pcb_x-neck_l-eps,-mouth_w/2-lip,beam-mouth_h/2-lip])
        cube([neck_l+eps+(outer ? 0 : eps),mouth_w+2*lip,mouth_h+2*lip]);
}
module receiver_mounts() {
    // Each web overlaps a rail, its screw post and both adjacent tunnel walls.
    start = sensor_face-2;
    depth = pcb_x-rib_setback-start;
    for (sy=[-1,1], sz=[-1,1]) {
        y = sy*10.16;
        z = beam+sz*10.16;
        along_x(sensor_face-eps,y,z,6,pcb_gap+eps);
        hull() {
            along_x(start,y,z,6,depth);
            translate([start+depth/2,sy*mouth_w/2,beam+sz*mouth_h/2])
                cube([depth,3.6,3.6],center=true);
        }
    }
}
module optics() {
    difference() {
        union() {
            translate([-19,-20,0]) cube([sensor_face+19,40,seat]);
            at_optic_screws() cylinder(d=7,h=8);
            // Three thin-walled features share the same horizontal optical axis.
            translate([-sleeve_x/2,-sleeve_y/2,0]) cube([sleeve_x,sleeve_y,tube_top]);
            along_x(socket_face,0,beam,20,-socket_face);
            translate([socket_face,-4,0]) cube([-socket_face,8,beam]);
            // Side rails carry the four fasteners outside the divergent walls.
            for(y=[-10.16,10.16])
                translate([sensor_face-4,y-3,0]) cube([4,6,beam+13.16]);
            receiver_profile(true);
            receiver_mounts();
        }
        translate([-pocket_x/2,-pocket_y/2,seat])
            cube([pocket_x,pocket_y,tube_top]);
        along_x(socket_face-eps,0,beam,beam_d,exit_x-socket_face+eps);
        receiver_profile(false);
        for(y=[-10.16,10.16],dz=[-10.16,10.16])
            along_x(sensor_face-3,y,beam+dz,2.5*pilot_ratio,3+pcb_gap+2*eps);
        at_optic_screws() translate([0,0,-eps]) cylinder(d=3*pilot_ratio,h=7+eps);
    }
}
// Panel is defined in assembled orientation, z=0 at underside.
module panel() {
    difference() {
        union() {
            cube([case_l,case_w,lid_t]);
            for(dx=[-12.065,12.065],dy=[-13.335,13.335])
                translate([oled_x+dx,oled_y+dy,-3]) cylinder(d=5.4,h=3+eps);
        }
        translate([optic_x-sleeve_x/2-0.4,optic_y-sleeve_y/2-0.4,-eps])
            cube([sleeve_x+0.8,sleeve_y+0.8,lid_t+5]);
        translate([oled_x-11.5,oled_y+3.53-6,-eps]) cube([23,12,lid_t+2*eps]);
        for(dx=[-12.065,12.065],dy=[-13.335,13.335])
            translate([oled_x+dx,oled_y+dy,-3-eps]) cylinder(d=2*pilot_ratio,h=4.6+eps);
        at_lid_screws() translate([0,0,-eps]) cylinder(d=m3_clearance,h=lid_t+2*eps);
    }
}
module cap() {
    inner=cap_inner+0.7;
    difference() {
        union() {
            translate([-inner/2-2,-inner/2-2,0]) cube([inner+4,inner+4,cap_depth+2]);
            translate([-sleeve_x/2,-sleeve_y/2,-2]) cube([sleeve_x,sleeve_y,2+eps]);
        }
        translate([-pocket_x/2-0.3,-pocket_y/2-0.3,-2-eps])
            cube([pocket_x+0.6,pocket_y+0.6,3.6+2*eps]);
        translate([-inner/2,-inner/2,1.6]) cube([inner,inner,cap_depth-1.6]);
    }
}
// Reference board in sensor coordinates, components face the illuminated sample.
module sensor_board(x) {
    color("FireBrick") difference() {
        translate([x,-12.7,beam-12.7]) cube([1.6,25.4,25.4]);
        for(y=[-10.16,10.16],dz=[-10.16,10.16])
            along_x(x-eps,y,beam+dz,3.1,1.6+2*eps);
    }
    color("Black") translate([x-1,-1.55,beam-1]) cube([1,3.1,2]);
}
module assembled(closed) {
    color("SlateGray") base();
    translate([optic_x,optic_y,floor_t]) rotate([0,0,optics_rotated ? 180 : 0]) {
        color("DimGray") optics();
        color("DarkOrange") translate([socket_face-2,0,beam]) rotate([0,90,0]) insert(10,beam_d,cartridge_d);
        // Reference envelopes only, never exported as printable parts.
        %translate([-cuvette_w/2,-cuvette_d/2,seat]) cube([cuvette_w,cuvette_d,cuvette_h]);
        sensor_board(sensor_face+pcb_gap);
    }
    color("Ivory") translate([board_x,board_y,floor_t]) cube([breadboard_l,breadboard_w,9]);
    if (closed) {
        color("LightSlateGray") translate([0,0,rim_z]) panel();
        translate([optic_x,optic_y,rim_z+lid_t]) cap();
    }
}
if (is_undef($assembly_only)) {
if(part=="open" || part=="closed") assembled(part=="closed");
if(part=="layout") {
    assembled(false);
    translate([case_l+14,0,3]) color("LightSlateGray") panel();
    translate([case_l+42,24,5+lid_t]) color("DarkOrange") cap();
}
if(part=="sensor_detail") {
    color("SlateGray") optics();
    sensor_board(sensor_face+pcb_gap+15); // exploded 15 mm along the screw axes
}
if(part=="path_section") {
    // Vertical section along the beam; board shown at its seated position.
    intersection() {
        color("SlateGray") optics();
        translate([socket_face-1,0,0]) cube([pcb_x-socket_face+5,30,tube_top+1]);
    }
    sensor_board(pcb_x);
}
if(part=="base") base();
if(part=="optics") optics();
if(part=="lid") translate([0,case_w,lid_t]) rotate([180,0,0]) panel();
if(part=="cap") translate([0,0,cap_depth+2]) rotate([180,0,0]) cap();
if(part=="rgb_insert") insert(10,beam_d,cartridge_d);
if(part=="white_insert") insert(5,beam_d,cartridge_d);
if(part=="cuvette_fit") difference() {
    cube([sleeve_x,sleeve_y,6]);
    translate([2.5,2.5,-eps]) cube([pocket_x,pocket_y,6+2*eps]);
}
// Flat on bed. Vertical pilots from left to right are M2 and M3;
// the horizontal pilot on the right end reproduces the sensor mounting axis.
if(part=="pilot_test") difference() {
    cube([30,9,11]);
    for(pair=[[5,2,4.6],[14,3,10]])
        translate([pair[0],4.5,11-pair[2]]) cylinder(d=pair[1]*pilot_ratio,h=pair[2]+eps);
    along_x(21,4.5,5.5,2.5*pilot_ratio,9+eps);
}
}
