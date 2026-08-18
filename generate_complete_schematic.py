"""Generate complete power supply schematic with pre-made LC filter boards."""
import schemdraw
from schemdraw import elements as elm

# ═══════════════════════════════════════════════════════════════════════
# COMPLETE SYSTEM SCHEMATIC
# Using: GX16-5 -> 3x pre-made LC boards -> cap multipliers -> barrier strip
# ═══════════════════════════════════════════════════════════════════════

with schemdraw.Drawing(file='schematic_complete.svg', show=False) as d:
    d.config(fontsize=11, unit=3.0)
    
    # TITLE
    d += elm.Label().label('MP4RC Preamp — Complete Power Supply Schematic', fontsize=14)
    d += elm.Label().label('External T-50C PSU >> GX16-5 >> Pre-made LC Boards >> Cap Multipliers >> Barrier Strip', fontsize=9)
    d += elm.Line().down()
    d += elm.Line().down()
    
    # ═══ GX16-5 INPUT ═══
    d.push()
    d += elm.Label().label('GX16-5\nINPUT', fontsize=8)
    d += elm.Line().down()
    d += elm.Line().right()
    
    # ===========================
    # +5V RAIL (top)
    # ===========================
    d += elm.Label().label('Pin 2: +5V', fontsize=8, loc='top')
    d += elm.Line().right()
    d += elm.Line().right()
    
    # Fuse F1
    d += elm.Label().label('F1\n2A', fontsize=7, loc='top')
    d += elm.Line().right()
    d += elm.Line().right()
    
    # Pre-made LC Board 1 (+5V, 4A)
    d += elm.Rect().label('LC Board\n4A\n+5V', fontsize=7).right()
    d += elm.Line().right()
    
    # +5V output direct to barrier strip
    d += elm.Label().label('+5V OUT\n(to Breakout)', fontsize=8)
    
    d.pop()
    
    # ===========================
    # +15V RAIL (middle)
    # ===========================
    d.push()
    d += elm.Line().down()
    d += elm.Line().down()
    d += elm.Line().down()
    d += elm.Line().right()
    
    d += elm.Label().label('Pin 3: +15V', fontsize=8, loc='top')
    d += elm.Line().right()
    d += elm.Line().right()
    
    # Fuse F2
    d += elm.Label().label('F2\n500mA', fontsize=7, loc='top')
    d += elm.Line().right()
    d += elm.Line().right()
    
    # Pre-made LC Board 2 (+15V, 2A)
    d += elm.Rect().label('LC Board 2\n2A\n+15V', fontsize=7).right()
    d += elm.Line().right()
    
    # Divider line
    d += elm.Line().right()
    d += elm.Dot()
    d.push()
    d += elm.Label().label('LC END', fontsize=6, color='gray', loc='top')
    d.pop()
    d += elm.Line().right()
    
    # R4 base resistor
    d.push()
    d += elm.Line().up()
    d += elm.Resistor().label('R4\n100', fontsize=7, loc='top').right()
    d += elm.Line().down()
    d += elm.Dot()
    d.pop()
    d += elm.Line().right()
    
    # Q1 NPN
    q1 = d.add(elm.BjtNpn().label('Q1\nTIP31C', fontsize=7, loc='top'))
    
    # Base cap C4
    d.push()
    d += elm.Line().at(q1.base).left()
    d += elm.Line().down()
    d += elm.Capacitor().label('C4\n10uF', fontsize=6, loc='bottom').down()
    d += elm.Ground().label('GND', fontsize=6)
    d.pop()
    
    # Emitter output
    d += elm.Line().at(q1.emitter).down()
    d.push()
    d += elm.Line().right()
    d += elm.Capacitor().label('C5\n100nF', fontsize=6).down()
    d += elm.Ground()
    d.pop()
    d += elm.Line().right()
    
    # Bleed
    d.push()
    d += elm.Line().down()
    d += elm.Resistor().label('Rbleed\n2.2k', fontsize=6, loc='bottom').down()
    d += elm.Ground()
    d.pop()
    
    d += elm.Line().right()
    d += elm.Label().label('+14.3V OUT\n(to Preamp Cards 1-4)', fontsize=8)
    
    d.pop()
    
    # ===========================
    # -15V RAIL (bottom)
    # ===========================
    d.push()
    d += elm.Line().down()
    d += elm.Line().down()
    d += elm.Line().down()
    d += elm.Line().right()
    
    d += elm.Label().label('Pin 4: -15V', fontsize=8, loc='top')
    d += elm.Line().right()
    d += elm.Line().right()
    
    # Fuse F3
    d += elm.Label().label('F3\n500mA', fontsize=7, loc='top')
    d += elm.Line().right()
    d += elm.Line().right()
    
    # Pre-made LC Board 3 (-15V, 2A)
    d += elm.Rect().label('LC Board 3\n2A\n-15V', fontsize=7).right()
    d += elm.Line().right()
    
    # Divider
    d += elm.Line().right()
    d += elm.Dot()
    d.push()
    d += elm.Label().label('LC END', fontsize=6, color='gray', loc='top')
    d.pop()
    d += elm.Line().right()
    
    # R5 base resistor
    d.push()
    d += elm.Line().down()
    d += elm.Resistor().label('R5\n100', fontsize=7, loc='bottom').right()
    d += elm.Line().up()
    d += elm.Dot()
    d.pop()
    d += elm.Line().right()
    
    # Q2 PNP
    q2 = d.add(elm.BjtPnp().label('Q2\nTIP32C', fontsize=7, loc='bottom'))
    
    # Base cap C6
    d.push()
    d += elm.Line().at(q2.base).left()
    d += elm.Line().up()
    d += elm.Capacitor().label('C6\n10uF', fontsize=6, loc='top').up()
    d += elm.Ground().label('GND', fontsize=6)
    d.pop()
    
    # Emitter output
    d += elm.Line().at(q2.emitter).up()
    d.push()
    d += elm.Line().right()
    d += elm.Capacitor().label('C7\n100nF', fontsize=6).up()
    d += elm.Ground()
    d.pop()
    d += elm.Line().right()
    
    # Bleed
    d.push()
    d += elm.Line().up()
    d += elm.Resistor().label('Rbleed\n2.2k', fontsize=6, loc='top').up()
    d += elm.Ground()
    d.pop()
    
    d += elm.Line().right()
    d += elm.Label().label('-14.3V OUT\n(to Preamp Cards 1-4)', fontsize=8)
    
    d.pop()

    # ═══ GND and SHIELD ═══
    d.push()
    d += elm.Line().down()
    d += elm.Line().down()
    d += elm.Line().down()
    d += elm.Line().down()
    d += elm.Line().right()
    d += elm.Label().label('Pin 1: GND', fontsize=8)
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Dot().label('STAR GND', fontsize=8, loc='top')
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Label().label('GND', fontsize=8)
    
    d.pop()
    
    # Shield
    d.push()
    d += elm.Line().down()
    d += elm.Line().down()
    d += elm.Line().right()
    d += elm.Label().label('Pin 5: SHIELD', fontsize=8)
    
    d.pop()

    # ═══ LEGEND ═══
    d += elm.Line().down()
    d += elm.Line().down()
    d += elm.Line().down()
    
    d += elm.Label().label('NOTES:', fontsize=9, loc='top')
    d += elm.Line().down()
    d += elm.Label().label('1. LC Boards are pre-made AliExpress EMI filters [1005005534477711]', fontsize=7)
    d += elm.Line().down()
    d += elm.Label().label('2. +5V: 4A LC board, no cap multiplier (digital rail)', fontsize=7)
    d += elm.Line().down()
    d += elm.Label().label('3. +15V rail: 2A LC board + TIP31C cap mult -> +14.3V clean', fontsize=7)
    d += elm.Line().down()
    d += elm.Label().label('4. -15V rail: 2A LC board + TIP32C cap mult -> -14.3V clean', fontsize=7)
    d += elm.Line().down()
    d += elm.Label().label('5. All grounds meet at single STAR GROUND point -> chassis earth bolt', fontsize=7)
    d += elm.Line().down()
    d += elm.Label().label('6. CMC (common-mode choke) can be added before LC boards if needed', fontsize=7)

print("Saved: schematic_complete.svg")
