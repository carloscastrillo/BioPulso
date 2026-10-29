// BioPulso original mechanical prototype. Units: mm. NO IP rating.
// Export one part using: openscad -o base.stl -D 'part="base"' biopulso.scad
// Check actual PCB, gland, gasket and screws before printing.
part = "assembly"; // base,lid,tray,hood,stake,trap_frame,trap_clip,camera_bracket
$fn = 64;
box_w = 100;
box_d = 76;
box_h = 44;
wall = 4;
floor_t = 3;
corner_r = 8;
lid_t = 4;
gasket_width = 2;
gasket_depth = 1.4;
screw_d = 3.4; // M3 clearance; use through bolts and nuts, not printed threads
gland_sensor_d = 12.4; // starting clearance for selected M12 gland: VERIFY drawing
gland_power_d = 16.4;  // starting clearance for selected M16 gland: VERIFY drawing
card_w = 100;
card_h = 150;
card_t = 1;
trap_border = 9;
arm_length = 300; // optical distance is experimental, adjust to focus/FOV
stake_length = 220;

assert(box_w >= 90 && box_d >= 68 && box_h >= 36, "Electronics space too small");
assert(wall >= 4 && wall > gasket_width, "Gasket needs enough rim material");
assert(gasket_depth < lid_t && gasket_depth < box_h - floor_t);
assert(card_w >= 70 && card_h >= 100);

module rr2(w,d,r) {
    assert(w>2*r && d>2*r);
    hull() for(x=[-w/2+r,w/2-r],y=[-d/2+r,d/2-r])
        translate([x,y]) circle(r=r);
}
module slab(w,d,h,r=4) { linear_extrude(h) rr2(w,d,r); }
module ear(x,y,z,h) { translate([x,y,z]) cylinder(h=h,r=6); }
module screw_locations(z=0) {
    for(x=[-box_w/2-3,box_w/2+3],y=[-box_d/2+14,box_d/2-14])
        translate([x,y,z]) children();
}
module gasket_ring2() {
    difference() {
        rr2(box_w-2,box_d-2,corner_r-1);
        rr2(box_w-2-2*gasket_width,box_d-2-2*gasket_width,corner_r-1-gasket_width);
    }
}
module gland(x,y,z,d) {
    translate([x,y,z]) rotate([90,0,0]) cylinder(d=d,h=wall+4,center=true);
}

module base() {
    difference() {
        union() {
            slab(box_w,box_d,box_h,corner_r);
            // Ears are outside the seal path; nuts are externally accessible.
            screw_locations(box_h-8) cylinder(h=8,r=6);
        }
        translate([0,0,floor_t]) slab(box_w-2*wall,box_d-2*wall,box_h,corner_r-wall);
        translate([0,0,box_h-gasket_depth]) linear_extrude(gasket_depth+0.1) gasket_ring2();
        screw_locations(box_h-9) cylinder(d=screw_d,h=10);
        gland(-28,-box_d/2,14,gland_sensor_d);
        gland(0,-box_d/2,14,gland_power_d);
        gland(28,-box_d/2,14,gland_sensor_d);
        // Optional external air/light bus. Cap watertight if unused.
        gland(0,box_d/2,14,gland_sensor_d);
    }
    for(x=[-34,34],y=[-22,22]) translate([x,y,floor_t])
        difference() {
            cylinder(d=8,h=7);
            translate([0,0,1]) cylinder(d=2.6,h=7); // pilot: self-tapping M3 after test
        }
}

module lid() {
    difference() {
        union() {
            slab(box_w+2,box_d+2,lid_t,corner_r+1);
            screw_locations() cylinder(h=lid_t,r=6);
        }
        screw_locations(-0.1) cylinder(h=lid_t+0.2,d=screw_d);
    }
}

module tray() {
    difference() {
        slab(78,54,2.4,3);
        for(x=[-34,34],y=[-22,22]) translate([x,y,-0.1]) cylinder(h=3,d=3.4);
        // Cable ties hold a DevKit: no claim of universal PCB mounting holes.
        for(x=[-26,26],y=[-15,15]) translate([x,y,-0.1])
            linear_extrude(3) rr2(11,3,1);
    }
}

module hood() {
    // Independent ventilated sun/rain shield; attach with straps to the stake.
    difference() {
        union() {
            slab(box_w+28,box_d+24,3,10);
            translate([0,box_d/2+8,-6.5]) cube([box_w+12,3,19],center=true);
            for(x=[-box_w/2-10,box_w/2+10])
                translate([x,0,-5]) cube([3,box_d+6,12],center=true);
        }
        for(x=[-18,18]) translate([x,box_d/2+8,-10])
            rotate([90,0,0]) linear_extrude(6,center=true) rr2(12,4,1);
    }
}

module stake() {
    // Flat stake prints without supports. Use bamboo/glass-fibre for wind loads.
    difference() {
        linear_extrude(8) polygon([[-15,0],[15,0],[15,stake_length-35],[0,stake_length],[-15,stake_length-35]]);
        for(y=[15,40,65]) translate([0,y,-0.1]) linear_extrude(9) rr2(21,4,1);
    }
}

module trap_frame() {
    // Open frame supports card edges only; does not cover rear adhesive area.
    difference() {
        slab(card_w+2*trap_border,card_h+2*trap_border,5,5);
        translate([0,0,-0.1]) slab(card_w-8,card_h-8,6,2);
        for(x=[-card_w/2-3,card_w/2+3],y=[-card_h/2+14,card_h/2-14])
            translate([x,y,-0.1]) cylinder(h=6,d=3.4);
        // Two slots clamp frame to a stake; open frame remains serviceable.
        for(y=[-card_h/2-4,card_h/2+4]) translate([0,y,-0.1])
            linear_extrude(6) rr2(24,3.5,1);
    }
}

module trap_clip() {
    // Four screw-down clips, rotate to release. M3 bolt + washer + nut.
    difference() {
        union() {
            slab(22,10,2.5,3);
            translate([6,0,-(card_t+0.6)/2]) cube([8,10,card_t+0.6],center=true);
        }
        translate([-6,0,-0.1]) cylinder(h=3,d=3.4);
    }
}

module camera_bracket() {
    // Flat beam, not a camera weather enclosure. Case fastens with cable ties.
    difference() {
        union() {
            translate([0,arm_length/2,0]) slab(24,arm_length,8,4);
            translate([0,arm_length-24,0]) slab(70,55,8,5);
            translate([0,22,0]) slab(60,44,8,5);
        }
        for(y=[18:20:arm_length-60]) translate([0,y,-0.1]) cylinder(h=9,d=5.4);
        for(y=[12,30]) translate([0,y,-0.1]) linear_extrude(9) rr2(42,4,1);
        for(x=[-25,25],y=[arm_length-38,arm_length-10])
            translate([x,y,-0.1]) linear_extrude(9) rr2(12,4,1);
    }
}

if(part=="base") base();
else if(part=="lid") lid();
else if(part=="tray") tray();
else if(part=="hood") hood();
else if(part=="stake") stake();
else if(part=="trap_frame") trap_frame();
else if(part=="trap_clip") trap_clip();
else if(part=="camera_bracket") camera_bracket();
else if(part=="assembly") {
    color("seagreen") base();
    color("lightgray") translate([0,0,floor_t+7]) tray();
    color("ivory") translate([0,0,box_h+18]) lid();
    color("white") translate([0,0,box_h+60]) hood();
    color("saddlebrown") translate([0,box_d/2+15,10]) rotate([-90,0,0]) stake();
} else assert(false,"Unknown part");
