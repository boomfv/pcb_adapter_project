"""Generate power filter schematics as SVG using schemdraw.
MP4RC Preamp — Pro-Level Power Filtering
Three rails: +5V (LC only), +15V (LC + NPN cap mult), -15V (LC + PNP cap mult)
"""
import schemdraw
from schemdraw import elements as elm

# ═══════════════════════════════════════════════════════════════════════
# FIGURE 1: +5V LC Filter (digital rail, no cap multiplier needed)
# ═══════════════════════════════════════════════════════════════════════

with schemdraw.Drawing(file='schematic_5v_lc.svg', show=False) as d:
    d.config(fontsize=12, unit=3.0)
    
    d += elm.Label().label('+5V Rail — LC Filter Only\n(fc=1kHz, -68dB @ 50kHz)', fontsize=12)
    d += elm.Line().down()
    d += elm.Line().right()
    
    d += elm.Label().label('+5V IN\n(from PSU)', fontsize=9)
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Label().label('F1 2A', fontsize=8, loc='top')
    d += elm.Line().right()
    d += elm.Line().right()
    
    d += elm.Inductor2().label('L1 47uH 3A', fontsize=8, loc='top')
    d += elm.Line().right()
    
    d.push()
    d += elm.Line().down()
    d += elm.Capacitor().label('C1a 470uF/25V', fontsize=7, loc='bottom').down()
    d += elm.Ground()
    d.pop()
    d += elm.Line().right()
    
    d.push()
    d += elm.Line().down()
    d += elm.Capacitor().label('C1b 100nF', fontsize=7, loc='bottom').down()
    d += elm.Ground()
    d.pop()
    d += elm.Line().right()
    
    d.push()
    d += elm.Line().down()
    d += elm.Capacitor().label('C1c 10uF MLCC', fontsize=7, loc='bottom').down()
    d += elm.Ground()
    d.pop()
    d += elm.Line().right()
    
    d.push()
    d += elm.Line().down()
    d += elm.Resistor().label('Rbleed 1k', fontsize=7, loc='bottom').down()
    d += elm.Ground()
    d.pop()
    
    d += elm.Line().right()
    d += elm.Label().label('+5V OUT\n(to breakout)', fontsize=9)
    d += elm.Label().label('L1=Bourns SRR1260-470M | C1a=Panasonic FM 470u/25V | F1=5x20mm', fontsize=7, loc='bottom')

print("Saved: schematic_5v_lc.svg")

# ═══════════════════════════════════════════════════════════════════════
# FIGURE 2: +15V — LC Filter + NPN Capacitance Multiplier
# ═══════════════════════════════════════════════════════════════════════

with schemdraw.Drawing(file='schematic_15v_pos.svg', show=False) as d:
    d.config(fontsize=11, unit=2.8)
    
    d += elm.Label().label('+15V Rail — LC Filter + NPN Capacitance Multiplier', fontsize=12)
    d += elm.Line().down()
    d += elm.Line().right()
    
    d += elm.Label().label('+15V IN', fontsize=9)
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Label().label('F2 500mA', fontsize=7, loc='top')
    d += elm.Line().right()
    d += elm.Line().right()
    
    d += elm.Inductor2().label('L2 100uH 1.5A', fontsize=8, loc='top')
    d += elm.Line().right()
    
    d.push()
    d += elm.Line().down()
    d += elm.Capacitor().label('C2a 220uF/35V', fontsize=7, loc='bottom').down()
    d += elm.Ground()
    d.pop()
    d += elm.Line().right()
    
    d.push()
    d += elm.Line().down()
    d += elm.Capacitor().label('C2b 100n+10u', fontsize=7, loc='bottom').down()
    d += elm.Ground()
    d.pop()
    d += elm.Line().right()
    
    d += elm.Label().label('=== LC END ===', fontsize=7, loc='top')
    d += elm.Line().right()
    
    # R4 base resistor
    d.push()
    d += elm.Line().up()
    d += elm.Resistor().label('R4 100', fontsize=8, loc='top').right()
    d += elm.Line().down()
    d += elm.Dot()
    d.pop()
    d += elm.Line().right()
    
    q1 = d.add(elm.BjtNpn().label('Q1 TIP31C', fontsize=8, loc='top'))
    
    # Base cap
    d.push()
    d += elm.Line().at(q1.base).left()
    d += elm.Line().down()
    d += elm.Capacitor().label('C4 10uF/50V', fontsize=7, loc='bottom').down()
    d += elm.Ground()
    d.pop()
    
    d += elm.Line().at(q1.emitter).down()
    d.push()
    d += elm.Line().right()
    d += elm.Capacitor().label('C5 100nF', fontsize=7).down()
    d += elm.Ground()
    d.pop()
    d += elm.Line().right()
    
    d.push()
    d += elm.Line().down()
    d += elm.Resistor().label('Rbleed 2.2k', fontsize=7, loc='bottom').down()
    d += elm.Ground()
    d.pop()
    
    d += elm.Line().right()
    d += elm.Label().label('+14.3V OUT', fontsize=9)
    d += elm.Label().label('Vout=Vin-0.7V | Ripple rej: ~50dB | Pd=0.25W @350mA', fontsize=7, loc='bottom')

print("Saved: schematic_15v_pos.svg")

# ═══════════════════════════════════════════════════════════════════════
# FIGURE 3: -15V — LC Filter + PNP Capacitance Multiplier
# ═══════════════════════════════════════════════════════════════════════

with schemdraw.Drawing(file='schematic_15v_neg.svg', show=False) as d:
    d.config(fontsize=11, unit=2.8)
    
    d += elm.Label().label('-15V Rail — LC Filter + PNP Capacitance Multiplier', fontsize=12)
    d += elm.Line().down()
    d += elm.Line().right()
    
    d += elm.Label().label('-15V IN', fontsize=9)
    d += elm.Line().right()
    d += elm.Line().right()
    d += elm.Label().label('F3 500mA', fontsize=7, loc='top')
    d += elm.Line().right()
    d += elm.Line().right()
    
    d += elm.Inductor2().label('L3 100uH 1A', fontsize=8, loc='top')
    d += elm.Line().right()
    
    d.push()
    d += elm.Line().down()
    d += elm.Capacitor().label('C3a 220uF/35V', fontsize=7, loc='bottom').down()
    d += elm.Ground()
    d.pop()
    d += elm.Line().right()
    
    d.push()
    d += elm.Line().down()
    d += elm.Capacitor().label('C3b 100n+10u', fontsize=7, loc='bottom').down()
    d += elm.Ground()
    d.pop()
    d += elm.Line().right()
    
    d += elm.Label().label('=== LC END ===', fontsize=7, loc='top')
    d += elm.Line().right()
    
    # R5 base resistor (PNP: goes down to GND)
    d.push()
    d += elm.Line().down()
    d += elm.Resistor().label('R5 100', fontsize=8, loc='bottom').right()
    d += elm.Line().up()
    d += elm.Dot()
    d.pop()
    d += elm.Line().right()
    
    q2 = d.add(elm.BjtPnp().label('Q2 TIP32C', fontsize=8, loc='bottom'))
    
    # Base cap
    d.push()
    d += elm.Line().at(q2.base).left()
    d += elm.Line().up()
    d += elm.Capacitor().label('C6 10uF/50V', fontsize=7, loc='top').up()
    d += elm.Ground()
    d.pop()
    
    d += elm.Line().at(q2.emitter).up()
    d.push()
    d += elm.Line().right()
    d += elm.Capacitor().label('C7 100nF', fontsize=7).up()
    d += elm.Ground()
    d.pop()
    d += elm.Line().right()
    
    d.push()
    d += elm.Line().up()
    d += elm.Resistor().label('Rbleed 2.2k', fontsize=7, loc='top').up()
    d += elm.Ground()
    d.pop()
    
    d += elm.Line().right()
    d += elm.Label().label('-14.3V OUT', fontsize=9)
    d += elm.Label().label('Same as +15V but PNP | Vout=-(Vin+0.7V) | All polarities reversed', fontsize=7, loc='bottom')

print("Saved: schematic_15v_neg.svg")

# ═══════════════════════════════════════════════════════════════════════
# FIGURE 4: Complete Wiring Diagram
# ═══════════════════════════════════════════════════════════════════════

with schemdraw.Drawing(file='schematic_wiring.svg', show=False) as d:
    d.config(fontsize=11, unit=2.5)
    
    d += elm.Label().label('Star Ground and Distribution Wiring', fontsize=12)
    d += elm.Line().down()
    d += elm.Line().down()
    
    d += elm.Label().label('GX16-5 INPUT                                       OUTPUT:', fontsize=9).right()
    d += elm.Line().down()
    d += elm.Line().down()
    
    d += elm.Line().right()
    d += elm.Label().label('Pin 2 (+5V)', fontsize=8).right()
    d += elm.Label().label(' >> [F1 2A] >> [L1 47uH] >> [C1a 470u] >> [C1b 100n]', fontsize=7).right()
    d += elm.Label().label(' >> +5V TO BREAKOUT PCB', fontsize=8).right()
    
    d += elm.Line().down()
    d += elm.Line().down()
    
    d += elm.Line().right()
    d += elm.Label().label('Pin 3 (+15V)', fontsize=8).right()
    d += elm.Label().label(' >> [F2 500mA] >> [L2 100uH] >> [C2a 220u] >> [C2b 100n+10u]', fontsize=7).right()
    d += elm.Label().label(' >> [R4 100] >> [Q1 TIP31C] >> [C5 100n] >> +15V TO CARDS', fontsize=7).right()
    
    d += elm.Line().down()
    d += elm.Line().down()
    
    d += elm.Line().right()
    d += elm.Label().label('Pin 4 (-15V)', fontsize=8).right()
    d += elm.Label().label(' >> [F3 500mA] >> [L3 100uH] >> [C3a 220u] >> [C3b 100n+10u]', fontsize=7).right()
    d += elm.Label().label(' >> [R5 100] >> [Q2 TIP32C] >> [C7 100n] >> -15V TO CARDS', fontsize=7).right()
    
    d += elm.Line().down()
    d += elm.Line().down()
    
    d += elm.Line().right()
    d += elm.Label().label('Pin 1 (GND)', fontsize=8).right()
    d += elm.Dot().label('* STAR GROUND *', fontsize=9).right()
    d += elm.Label().label('>> Chassis Earth Bolt (M4/M5)', fontsize=8).right()
    
    d += elm.Line().down()
    d += elm.Line().down()
    d += elm.Line().right()
    d += elm.Label().label('Pin 5 (Shield)', fontsize=8).right()
    d += elm.Label().label('>> Chassis Earth Bolt', fontsize=8).right()

    d += elm.Label().label('ALL grounds meet at ONE point. No daisy-chaining.', fontsize=7, loc='bottom')

print("Saved: schematic_wiring.svg")

print("\nAll 4 schematics generated successfully!")
