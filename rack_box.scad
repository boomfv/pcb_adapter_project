// ================================================================
// 19" 1U Rack Mount Project Box — Bambu A1 (256×256mm bed)
// Split into 3 body trays + 3 lid pieces + 2 ears (bolted)
// Depth: 8" (203mm) | Height: 1U (44.45mm) | Width: 19" (482.6mm)
// ================================================================

/* [Rack Dimensions] */
RACK_WIDTH      = 482.6;   // 19" overall panel width
HOLE_SPACING    = 465.0;   // M6 mounting holes center-to-center
BODY_DEPTH      = 203.2;   // 8 inches
BODY_HEIGHT     = 44.45;   // 1U external
WALL            = 3.0;     // wall thickness
FLOOR           = 2.5;     // bottom thickness
LID_THICK       = 2.5;     // top cover thickness
EAR_THICK       = 5.0;     // rack ear thickness
EAR_WIDTH       = 20.0;    // ear width beyond body
SCREW_BOSS_D    = 6.0;     // M3 screw boss diameter
SCREW_BOSS_HOLE = 3.2;     // M3 clearance hole
TOLERANCE       = 0.2;     // print tolerance gap

/* [Split Sections] */
// Body split into 3 trays: left, middle, right
// Each ≤ 240mm wide to fit A1 bed with margin
LEFT_W   = 175;   // left tray (with ear bolted on)
MID_W    = 132.6; // middle tray
RIGHT_W  = 175;   // right tray (with ear bolted on)
// Total: 175 + 132.6 + 175 = 482.6 ✓

INNER_H = BODY_HEIGHT - FLOOR - LID_THICK;  // internal height
INNER_D = BODY_DEPTH - 2 * WALL;            // internal depth

// ================================================================
// MODULES — render each piece individually for STL export
// ================================================================

module rack_ear(side="left") { // side = "left" or "right"
    ear_h = BODY_HEIGHT;        // full 1U height
    ear_w = EAR_WIDTH + WALL;   // protrusion width
    ear_d = BODY_DEPTH;
    hole_y = ear_h / 2;
    
    x_mirror = (side == "right") ? 1 : 0;
    
    translate([x_mirror ? -ear_w : 0, 0, 0])
    difference() {
        union() {
            // Main ear body
            cube([ear_w, ear_d, ear_h]);
            // Strengthening rib along top/bottom
            translate([0, 10, 0]) cube([ear_w, ear_d - 20, ear_h]);
        }
        // Rack mounting slot (M6, slotted vertically for adjustment)
        translate([ear_w/2, ear_d - 25, hole_y]) {
            rotate([90, 0, 0]) {
                cylinder(d=6.5, h=30, center=true, $fn=32);
                // Elongated slot
                translate([0, 0, 0])
                    cube([6.5, 30, 8], center=true);
            }
        }
        // Second mounting hole
        translate([ear_w/2, 25, hole_y]) {
            rotate([90, 0, 0]) {
                cylinder(d=6.5, h=30, center=true, $fn=32);
                cube([6.5, 30, 8], center=true);
            }
        }
        // Screw holes to attach ear to body (M3, countersunk)
        for(z = [8, ear_h - 8]) {
            translate([ear_w - WALL - 1, ear_d/2, z]) {
                rotate([0, 90, 0]) {
                    cylinder(d=SCREW_BOSS_HOLE, h=WALL + 2, $fn=16);
                    // Countersink
                    translate([0, 0, -1])
                        cylinder(d1=6.5, d2=SCREW_BOSS_HOLE, h=2.5, $fn=16);
                }
            }
        }
    }
}

module body_tray(section="left") {
    // section: "left", "mid", or "right"
    tray_w = (section == "left") ? LEFT_W :
             (section == "mid")  ? MID_W :
                                   RIGHT_W;
    tray_x = 0; // each piece starts at local origin
    
    // Main box shell
    difference() {
        // Outer shell
        cube([tray_w, BODY_DEPTH, BODY_HEIGHT]);
        
        // Inner cavity
        translate([WALL, WALL, FLOOR])
            cube([tray_w - 2*WALL, INNER_D, INNER_H + 0.01]);
        
        // Mating flange cutouts on sides (for joining sections)
        if (section != "left") {
            // Left edge: recess for overlap with left neighbor
            translate([0, WALL + 5, FLOOR])
                cube([WALL + TOLERANCE, INNER_D - 10, INNER_H/2]);
        }
        if (section != "right") {
            // Right edge: recess for overlap with right neighbor
            translate([tray_w - WALL - TOLERANCE, WALL + 5, FLOOR])
                cube([WALL + TOLERANCE, INNER_D - 10, INNER_H/2]);
        }
    }
    
    // Mating flanges (protruding tabs on edges)
    if (section == "left" || section == "mid") {
        // Right-side flange
        translate([tray_w - WALL - 1, WALL + 5, FLOOR + INNER_H/2])
            cube([WALL - 1, INNER_D - 10, INNER_H/2 - 0.5]);
    }
    if (section == "mid" || section == "right") {
        // Left-side flange
        translate([1, WALL + 5, FLOOR + INNER_H/2])
            cube([WALL - 1, INNER_D - 10, INNER_H/2 - 0.5]);
    }
    
    // Screw bosses for lid attachment (along top edges)
    for(x = [WALL + 10, tray_w - WALL - 10]) {
        for(y = [WALL + 10, BODY_DEPTH - WALL - 10]) {
            translate([x, y, BODY_HEIGHT - LID_THICK - 1])
                cylinder(d=SCREW_BOSS_D, h=LID_THICK + 1, $fn=16);
        }
    }
    
    // Screw bosses for joining sections horizontally
    if (section != "right") {
        for(y = [WALL + 20, BODY_DEPTH - WALL - 20]) {
            translate([tray_w - WALL - 5, y, FLOOR + INNER_H/2])
            rotate([0, 90, 0])
                difference() {
                    cylinder(d=SCREW_BOSS_D, h=WALL + 4, $fn=16);
                    cylinder(d=SCREW_BOSS_HOLE, h=WALL + 6, center=true, $fn=16);
                }
        }
    }
    
    // Ventilation slots on bottom
    for(x = [WALL + 15 : 25 : tray_w - WALL - 15]) {
        for(y = [WALL + 15 : 20 : BODY_DEPTH - WALL - 15]) {
            if (x > WALL + 15 && x < tray_w - WALL - 15) {
                translate([x, y, -0.01])
                    cube([3, 12, FLOOR + 1]);
            }
        }
    }
}

module body_lid(section="left") {
    tray_w = (section == "left") ? LEFT_W :
             (section == "mid")  ? MID_W :
                                   RIGHT_W;
    
    difference() {
        union() {
            cube([tray_w, BODY_DEPTH, LID_THICK]);
            // Alignment lip (fits inside tray)
            translate([WALL - TOLERANCE, WALL - TOLERANCE, LID_THICK - 0.5])
                cube([tray_w - 2*WALL + 2*TOLERANCE, INNER_D + 2*TOLERANCE, 1.5]);
        }
        // Screw holes for lid attachment
        for(x = [WALL + 10, tray_w - WALL - 10]) {
            for(y = [WALL + 10, BODY_DEPTH - WALL - 10]) {
                translate([x, y, -0.01])
                    cylinder(d=SCREW_BOSS_HOLE, h=LID_THICK + 2, $fn=16);
            }
        }
        // Ventilation slots
        for(x = [WALL + 20 : 30 : tray_w - WALL - 20]) {
            for(y = [WALL + 15 : 25 : BODY_DEPTH - WALL - 15]) {
                translate([x, y, -0.01])
                    cube([3, 15, LID_THICK + 2]);
            }
        }
    }
}

// ================================================================
// Assembly view (for reference, not for printing)
// ================================================================
module assembly() {
    // Left tray + ear
    color("DarkSlateGray") {
        translate([0, 0, 0]) body_tray("left");
        translate([0, 0, 0]) rack_ear("left");
    }
    // Middle tray
    color("SteelBlue") {
        translate([LEFT_W, 0, 0]) body_tray("mid");
    }
    // Right tray + ear
    color("DarkSlateGray") {
        translate([LEFT_W + MID_W, 0, 0]) body_tray("right");
        translate([LEFT_W + MID_W + RIGHT_W, 0, 0]) rack_ear("right");
    }
    // Lids (raised for visibility)
    color("LightSteelBlue", 0.5) {
        translate([0, 0, BODY_HEIGHT + 5]) body_lid("left");
        translate([LEFT_W, 0, BODY_HEIGHT + 5]) body_lid("mid");
        translate([LEFT_W + MID_W, 0, BODY_HEIGHT + 5]) body_lid("right");
    }
}

// ================================================================
// EXPORT: Uncomment one section at a time to render STL
// ================================================================

// Use OpenSCAD customizer or comment/uncomment to export each part:

// Rack ears (print 2: left + right)
// rack_ear("left");
// rack_ear("right");

// Body trays (print 3: left, mid, right)
// body_tray("left");
// body_tray("mid");
// body_tray("right");

// Body lids (print 3: left, mid, right)
// body_lid("left");
// body_lid("mid");
// body_lid("right");

// Full assembly view
assembly();

// ================================================================
// PLATE FITMENT CHECK
// ================================================================
echo(str("=== BAMBU A1 PLATE CHECK (256×256mm) ==="));
echo(str("Left tray:   ", LEFT_W,   " × ", BODY_DEPTH, " mm → ", LEFT_W <= 240 && BODY_DEPTH <= 240 ? "✓ OK" : "✗ TOO BIG"));
echo(str("Middle tray: ", MID_W,    " × ", BODY_DEPTH, " mm → ", MID_W  <= 240 && BODY_DEPTH <= 240 ? "✓ OK" : "✗ TOO BIG"));
echo(str("Right tray:  ", RIGHT_W,  " × ", BODY_DEPTH, " mm → ", RIGHT_W<= 240 && BODY_DEPTH <= 240 ? "✓ OK" : "✗ TOO BIG"));
echo(str("Ear:         ", EAR_WIDTH+WALL, " × ", BODY_DEPTH, " mm → ✓ OK"));
echo(str("Total width: ", LEFT_W + MID_W + RIGHT_W, " mm (target: ", RACK_WIDTH, ")"));
echo(str("Internal:    ", LEFT_W+MID_W+RIGHT_W-6*WALL, " × ", INNER_H, " × ", INNER_D, " mm"));
