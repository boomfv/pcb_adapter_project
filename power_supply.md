# Power Supply — MP4RC Preamp Enclosure

## Purchased Unit
- **AliExpress Listing**: [1005009759020678](https://www.aliexpress.com/item/1005009759020678.html)
- **Model**: T-50C (5V / +15V / -15V triple output)
- **Variant Selected**: T-50C (others: T-50A 5V/12V/-5V, T-50B 5V/12V/-12V, T-50D 5V/12V/24V)
- **Type**: AC-DC switching power supply, 50W total
- **Store**: ZPETZANE ELECTRICAL Store (97.1% positive, 377+ sold)
- **Price**: ~C$38.44

## Output Rails (T-50C — typical Mean Well T-50 series specs)

| Rail | Voltage | Current | Power | Usage |
|------|---------|---------|-------|-------|
| CH1  | +5V     | 4A      | 20W   | DIN96 breakout (ESP32, MCP23017, I2C peripherals) + front-panel logic |
| CH2  | +15V    | 1A      | 15W   | MP4RC analog preamp cards (op-amps, relays) |
| CH3  | -15V    | 0.5A    | 7.5W  | MP4RC analog preamp cards (op-amps, relays) |
|      | **Total** |        | **42.5W** (within 50W rating) |

## Physical
- **Dimensions**: 16 × 10 × 4 cm
- **Weight**: 0.53 kg
- **Input**: AC mains, 50/60Hz (universal)

## ⚠️ Important Notes

1. **This is a switching supply**, not linear. For a mic preamp, switching noise
   could couple into the audio path. Mitigations:
   - Keep PSU external (outside the 1U enclosure) — already decided
   - Ferrite bead or LC filter on each DC rail at enclosure entry
   - Linear post-regulation for sensitive analog rails if needed
   - Keep DC cable runs short and twisted (GND paired with each rail)

2. **+15V is 1A, not 2A** — T-50C CH2 is rated 1A. Estimated preamp draw
   (~160-320mA per rail for 4ch) leaves ~3x headroom on +15V and ~1.5x on -15V.

3. **-15V at 0.5A is the limiting rail** — if all 4 channels draw ~80mA each
   (320mA total), that's 64% of the -15V budget. Tight but workable. Don't
   add loads to -15V beyond the preamp cards.

4. **5V at 4A is generous** — ESP32 peaks ~500mA TX, MCP23017+MUX draw ~10mA,
   leaving >3A for LEDs, relay drive, or future expansion.

## Connector
- **GX16-5 aviation connector** on enclosure rear panel
- Pinout: 1=GND, 2=+5V, 3=+15V, 4=-15V, 5=Chassis/Shield
- Inside enclosure: feeds the filter chain below

---

# ⚡ Pro-Level Power Filtering System

## Architecture Overview

```
EXTERNAL                                   INTERNAL (1U Enclosure)
┌──────────┐                               ┌──────────────────────────────────────────────┐
│          │   DC cable (5 wires)          │  GX16-5                                       │
│  T-50C   │═══════════════════════════════╪══► ║                                         │
│  PSU     │   twisted pairs               │    ║   ┌─────────┐   ┌───────────────┐        │
│          │   +5V/GND, +15V/GND, -15V/GND │    ╚═══╪═►  CMC   ├───┤ 3× LC Boards  ├──┐     │
└──────────┘                               │        │ (common-│   │ (pre-made)     │  │     │
                                           │        │  mode)  │   └───────────────┘  │     │
                                           │        └─────────┘                      │     │
                                           │                                           │     │
                                           │   ┌──────────────────────────────────────┘     │
                                           │   │   ┌─────────────────┐                      │
                                           │   └───┤  Cap Multiplier  ├──► Clean ±15V       │
                                           │       │  (perfboard)     │                      │
                                           │       └─────────────────┘                      │
                                           │                           │                     │
                                           │   +5V ────────────────────┤                     │
                                           │                           ▼                     │
                                           │                   ┌──────────────┐             │
                                           │                   │ BARRIER STRIP │──► Cards    │
                                           │                   │ +5V GND ±15V  │             │
                                           │                   └──────┬───────┘             │
                                           │                          │                     │
                                           │                     ★ STAR GROUND              │
                                           │                     (single point)             │
                                           └──────────────────────────────────────────────┘

Noise rejection chain for ±15V rails:
  T-50C ripple (~150mVpp) → CMC (-30dB CM) → LC Board (-50dB) → Cap Mult (-50dB)
  = ~ -130dB total → <0.05µV residual at preamp input → INAUDIBLE at 60dB gain ✅
```

## Signal Chain Detail

```
+5V RAIL (digital — LC only, no cap mult needed):
  GX16 pin 2 ──► [F1 2A fuse] ──► [2A LC Board] ──► Barrier Strip +5V_OUT

+15V RAIL (analog — full chain):
  GX16 pin 3 ──► [CMC ch1] ──► [F2 500mA fuse] ──► [2A LC Board] ──► [Cap Mult (NPN)] ──► Barrier Strip +15V_OUT

-15V RAIL (analog — full chain, PNP mirror):
  GX16 pin 4 ──► [CMC ch2] ──► [F3 500mA fuse] ──► [2A LC Board] ──► [Cap Mult (PNP)] ──► Barrier Strip -15V_OUT

GND:
  GX16 pin 1 ──► STAR GROUND POINT (all returns meet here)
```

---

## Bill of Materials

### Pre-Made Boards (AliExpress)

| Qty | Item | Link | Spec | Price (ea) |
|-----|------|------|------|------------|
| 3 | **LC Filter Board (2A)** | [1005005534477711](https://www.aliexpress.com/item/1005005534477711.html) | ✅ **ORDERED 2026-08-05** — one 2A board per rail (+5V/+15V/-15V). 2A covers the +5V rail's ~700mA peak with ~3× headroom, so the 4A variant was dropped | ~C$3 ea |

### Connectors & Fusing

| Qty | Ref | Part | Value / Spec | Source |
|-----|-----|------|-------------|--------|
| 1 | — | GX16-5 chassis female + cable male pair | 5-pin aviation, 5A/pin | AliExpress "GX16-5 connector" |
| 1 | F1 | Fuse + holder, 5×20mm | **2A slow-blow** | AliExpress "5x20 fuse holder PCB" |
| 2 | F2,F3 | Fuse + holder, 5×20mm | **500mA slow-blow** | AliExpress "5x20 fuse holder PCB" |
| 1 | — | Barrier strip, 5-position | 15A, pitch 8-10mm | AliExpress "5 position barrier strip" |

### Capacitance Multiplier Parts (×2: one for +15V NPN, one for -15V PNP)

| Qty | Ref | Part | Value / Spec | Source |
|-----|-----|------|-------------|--------|
| 1 | Q1 | NPN power transistor | **TIP31C** or BD139, TO-220 | AliExpress "TIP31C transistor" |
| 1 | Q2 | PNP power transistor | **TIP32C** or BD140, TO-220 | AliExpress "TIP32C transistor" |
| 2 | R4,R5 | Resistor, metal film | **100Ω, 0.25W** | AliExpress "100 ohm 1/4W resistor" |
| 2 | C4,C6 | Al electrolytic | **10µF, 50V** | AliExpress "10uF 50V electrolytic" |
| 2 | C5,C7 | MLCC X7R | **100nF, 50V** | AliExpress "100nF ceramic capacitor" |
| 2 | — | TO-220 heatsink | Small clip-on, ~20°C/W | AliExpress "TO-220 heatsink" |
| 2 | — | TO-220 insulator kit | Mica pad + bush | AliExpress "TO-220 insulation kit" |

### Common-Mode Choke (CMC — build on same perfboard)

| Qty | Ref | Part | Value / Spec | Source |
|-----|-----|------|-------------|--------|
| 1 | CMC | Common-mode choke | 2× 3.3mH, ≥2A, e.g. Bourns SRF0905-3R3M | AliExpress "3.3mH common mode choke 2A" |
| 2 | Cy1,Cy2 | Y1 safety capacitor | 2.2nF, 250VAC | AliExpress "2.2nF Y1 capacitor" |

### Perfboard & Wiring

| Qty | Part | Spec |
|-----|------|------|
| 1 | Perfboard | ~50×70mm, single-sided, 2.54mm pitch |
| — | Solid core wire | 22 AWG, for perfboard traces |
| — | Hookup wire | 18 AWG stranded, colors: red (+5V), yellow (+15V), blue (-15V), black (GND), green (shield) |
| — | Heat shrink tubing | Assorted sizes |
| — | Wire ferrules | For barrier strip connections |
| — | Chassis earth bolt + ring lugs | M4 or M5, for star ground tie point |

---

## Capacitance Multiplier Circuit

### +15V Version (NPN — TIP31C)

```
  Vin (+15V from LC board) ──┬── R4 (100Ω) ──┬── Base ──┐
                             │               │          │
                             │         C4 (10µF/50V)    │  Q1 (TIP31C NPN)
                             │            +  │          │   TO-220
                             │               │     C ───┼──► Vout (~+14.3V, ultra-clean)
                             │               ├──────────┤
                             │               │          │
                            GND             GND    E ───┤
                                                       C5 (100nF)
                                                        │
                                                       GND

  Vout = Vin - Vbe (~0.7V) = ~14.3V — perfectly fine for ±15V op-amps
  Ripple rejection: ~50dB additional (RC filter on base × transistor β)
  Power dissipation at 350mA: P = (15V - 14.3V) × 0.35A = 0.25W — no heatsink needed
  But still use a small clip-on for safety during fault conditions
```

### -15V Version (PNP — TIP32C, polarity flipped)

```
  Vin (-15V from LC board) ──┬── R5 (100Ω) ──┬── Base ──┐
                             │               │          │
                             │         C6 (10µF/50V)    │  Q2 (TIP32C PNP)
                             │            +  │          │   TO-220
                             │               │     C ───┼──► Vout (~-14.3V, ultra-clean)
                             │               ├──────────┤
                             │               │          │
                            GND             GND    E ───┤
                                                       C7 (100nF)
                                                        │
                                                       GND

  Same circuit, PNP transistor, negative rail. All polarities reversed.
  Same Vbe drop (~0.7V), same ripple rejection, same power dissipation.
```

### Note: 0.7V Drop

The cap multiplier drops ~0.7V across the transistor Vbe. The preamp cards
use ±15V op-amps, which typically operate from ±5V to ±18V. ±14.3V is well
within range and makes no difference to headroom or noise performance.

---

## Complete Wiring Diagram

```
 ┌─────────────────────────────────────────────────────────────────────┐
 │                          REAR PANEL (inside)                         │
 │                                                                     │
 │  ┌───────┐                                                          │
 │  │ GX16-5│  Female chassis connector, viewed from solder side       │
 │  │  ╔═╗  │                                                          │
 │  │  ║1║──┼──── BLACK ──────────────────────────────────┐            │
 │  │  ║2║──┼──── RED ──────► [F1 2A] ──► [2A LC] ───────┼── +5V     │
 │  │  ║3║──┼──── YELLOW ───► [CMC] ──► [F2 500mA] ► [2A LC] ─► [CM+] ─ +15V │
 │  │  ║4║──┼──── BLUE ─────► [CMC] ──► [F3 500mA] ► [2A LC] ─► [CM-] ─ -15V │
 │  │  ║5║──┼──── GREEN ──── to chassis earth bolt (if earthed)       │
 │  └───────┘                    │                    │       │         │
 │                               │                    │       │         │
 │                  ┌────────────┘                    │       │         │
 │                  ▼                                 ▼       ▼         │
 │              ┌────────┐                    ┌──────────────┐          │
 │              │  CMC   │                    │ CAP MULT     │          │
 │              │ 3.3mH  │                    │ PERFBOARD    │          │
 │              │ 2-ch   │                    │              │          │
 │              │        ├────────────────────┤ +15V IN ──►  │          │
 │              │        ├────────────────────┤ -15V IN ──►  │          │
 │              └────────┘                    │              │          │
 │                                            │ +15V OUT ──► │          │
 │                  ┌─────────────────────────┤ -15V OUT ──► │          │
 │                  │                         └──────┬───────┘          │
 │                  │                                │                  │
 │                  ▼                                ▼                  │
 │  ┌─────────────────────────────────────────────────────────────┐    │
 │  │                     BARRIER STRIP                            │    │
 │  │  ┌──────┬──────┬──────┬──────┬──────┐                       │    │
 │  │  │ +5V  │ GND  │ +15V │ -15V │ SHD  │                       │    │
 │  │  │      │  ★   │      │      │      │                       │    │
 │  │  └──────┴──────┴──────┴──────┴──────┘                       │    │
 │  │         │                                                    │    │
 │  └─────────┼────────────────────────────────────────────────────┘    │
 │            │                                                         │
 │            ▼  ★ STAR GROUND POINT (all grounds tie here, and         │
 │               nowhere else. Run a heavy wire to chassis bolt.)        │
 │                                                                       │
 └───────────────────────────────────────────────────────────────────────┘

  To cards:
    +5V  → DIN96 Breakout (ESP32 + peripherals)
    GND  → All cards (each gets its own wire from barrier strip)
    +15V → Preamp cards 1-4
    -15V → Preamp cards 1-4
```

### LC Board Connections

The AliExpress LC boards have IN+/IN- and OUT+/OUT- pads:

```
  [FUSE] ──► IN+  ┌──────────┐  OUT+ ──► next stage
            IN-  │ LC BOARD │  OUT-
            GND  └──────────┘  GND
```

**Ground wiring:** Do NOT daisy-chain board grounds. Run each board's GND
pad individually back to the STAR GROUND point on the perfboard. The LC
boards share an internal ground plane — isolate them at the star point.

**⚠️ -15V board: reverse the electrolytics before installing.** These boards
use polarized electrolytic caps between the filtered conductor and the
pass-through — correct as shipped for +5V/+15V, but on the -15V rail the
filtered conductor sits at -15V and the caps are reverse-biased (they will
run hot, vent, and fail). Fix: desolder the electrolytics on the board
designated for -15V and reinstall them flipped (or replace with same-value
≥35V film/bipolar parts). MLCCs are non-polarized and don't care. If the
boards have a power-indicator LED, flip or remove it on the -15V board too
(reverse-biased LEDs die above ~5V).

### When the boards arrive — 5-minute inspection

1. **Topology:** confirm it's a pi filter (C → series L → C, input to
   output). Trace it once with a DMM; don't trust the silkscreen.
2. **Cap voltage rating:** read the electrolytic cans. For the ±15V rails
   you want ≥25V (35V preferred). Boards are marketed for 48V systems so
   they're likely fine — verify anyway. If a board has 16V caps, use it on
   +5V only.
3. **DMM sanity checks:** IN+→OUT+ should read near 0Ω (through the
   inductor); IN+→IN- should be open (no shorted cap).
4. **Pick the -15V board now** and do the cap flip (above) before it goes
   anywhere near the enclosure.

---

## Perfboard Build Guide

### Layout (50×70mm, component side)

```
  ┌────────────────────────────────────────────────┐
  │  CMC (common-mode choke, 2 channels)           │
  │  ┌──────┐                                      │
  │  │ ○  ○ │ ch1: YELLOW (+15V) in/out            │
  │  │ ○  ○ │ ch2: BLUE (-15V) in/out              │
  │  └──────┘                                      │
  │    │  │                                        │
  │    │  └──────────────────────┐                 │
  │    │                         │                 │
  │    ▼                         ▼                 │
  │  ┌─────────────────┐  ┌─────────────────┐     │
  │  │ +15V CAP MULT   │  │ -15V CAP MULT   │     │
  │  │                 │  │                 │     │
  │  │  R4  100Ω       │  │  R5  100Ω       │     │
  │  │  ┌──[══]──┐     │  │  ┌──[══]──┐     │     │
  │  │  │        │     │  │  │        │     │     │
  │  │ [C4 10µF] B Q1 │  │ [C6 10µF] B Q2  │     │
  │  │  │   +    │TIP31│  │  │   +    │TIP32│     │
  │  │  ├────────┤  C──┼──┤  ├────────┤  C──┼──┐  │
  │  │  │        │  E──┼──┤  │        │  E──┼──┤  │
  │  │ GND      GND OUT │  │ GND      GND OUT │  │
  │  │         [100nF]  │  │         [100nF]  │  │
  │  │           │       │  │           │      │  │
  │  └───────────┼───────┘  └───────────┼──────┘  │
  │              │                      │         │
  │              └──────────┬───────────┘         │
  │                         │                     │
  │                    ★ STAR GROUND PAD          │
  └────────────────────────┼─────────────────────┘
                           │
                    to chassis bolt
```

### Step-by-Step Build

1. **Place CMC** at top of perfboard. Solder its 4 pins.
2. **+15V cap mult (left side):** Solder R4 (100Ω), C4 (10µF, observe polarity), Q1 (TIP31C). The transistor's base goes to the R4-C4 junction, collector to the LC board OUT+, emitter to the output pad. Add C5 (100nF) from output to GND.
3. **-15V cap mult (right side):** Mirror of above. Q2 is TIP32C (PNP), note reversed polarity. Collector to negative LC board OUT-, emitter to output pad. Add C7 (100nF).
4. **Star ground bus:** Run a thick bare copper wire across the bottom of the board. All GND connections solder to this bus. Attach a ring-terminal wire from this bus to the chassis earth bolt.
5. **Insulate TO-220 tabs:** The metal tab on TO-220 is connected to the collector. Use mica pads + plastic bushings to insulate from the perfboard (prevents shorts if they touch).
6. **Clip-on heatsinks:** Slide onto TO-220 packages. At 0.25W dissipation they run cool, but they provide safety margin.

---

## PSU Cable Build

1. GX16-5 male (cable end), solder 5 wires
2. Wire colors: Red (+5V), Yellow (+15V), Blue (-15V), Black (GND), Green (Shield)
3. Twist each power wire with a black GND return: Yellow+Black, Blue+Black, Red+Black
4. PSU end: ferrules or ring terminals for T-50C screw terminals
5. Cable length: 1-2m, keep it short

---

## Test Procedure

1. **Unloaded test:** Connect PSU, measure at barrier strip. Expected:
   - +5V: 4.9-5.1V
   - +15V: 14.0-14.5V (Vbe drop)
   - -15V: -14.0 to -14.5V
2. **Oscilloscope check:** If available, probe each rail — should be flat line, no ringing
3. **If oscillation:** Add 100Ω base stopper resistor directly at transistor base pin
4. **Load test:** Connect one preamp card, verify no voltage sag, no audible buzz
5. **Connect all cards:** Measure again, listen for noise floor

---

## Performance Estimates

| Stage | +5V Rail | +15V Rail | -15V Rail |
|-------|----------|-----------|-----------|
| Raw T-50C ripple | ~150mVpp | ~150mVpp | ~150mVpp |
| After CMC (CM only) | -30dB CM | -30dB CM | -30dB CM |
| After LC board | ~470µVpp (-50dB) | ~470µVpp (-50dB) | ~470µVpp (-50dB) |
| After Cap Multiplier | N/A | **~1.5µVpp** (-50dB) | **~1.5µVpp** (-50dB) |
| **Final residual** | ~470µVpp (digital, OK) | **~1.5µVpp** | **~1.5µVpp** |

At 60dB preamp gain: 1.5µVpp → 1.5mVpp at output. **Inaudible.** ✅

---

## AliExpress Shopping List (Copy-Paste Search Terms)

```
GX16-5 aviation connector male+female pair
5x20mm fuse holder PCB mount
2A slow-blow fuse 5x20mm
5-position barrier strip 15A
"1005005534477711" 2A ×3           ← ✅ ORDERED 2026-08-05 (all three rails)
TIP31C transistor TO-220
TIP32C transistor TO-220
100 ohm 1/4W metal film resistor
10uF 50V aluminum electrolytic capacitor
100nF 50V ceramic capacitor
3.3mH common mode choke 2A
2.2nF Y1 safety capacitor 250VAC
TO-220 heatsink clip-on
TO-220 mica insulator kit
perfboard 50x70mm
```

---

## Decision Log
- 2026-08-05: Power supply kept external to 1U enclosure (noise isolation)
- 2026-08-05: PSU model: T-50C confirmed
- 2026-08-05: Pro-level filtering chosen: CMC → pre-made LC boards → cap multiplier
- 2026-08-05: +5V rail: 4A LC board only (digital, no cap mult needed)
- 2026-08-05: ±15V rails: 2A LC board + TIP31C/TIP32C cap multiplier
- 2026-08-05: Star ground topology with single-point tie to chassis
- 2026-08-05: AliExpress LC filter boards [1005005534477711] selected as LC stage
- 2026-08-05: LC boards ORDERED — 3× 2A variant ("2A 4A 10A 20A DC LC Filter EMI Electromagnetic Interference Filter", listing 1005005534477711). 2A used on +5V too (rail peaks ~700mA → ~3× headroom); 4A variant dropped. Noted: -15V board needs its electrolytics reversed (see LC Board Connections).



```
                       LC FILTER BOARD (perfboard or custom PCB)
 ┌─────────────────────────────────────────────────────────────────────┐
 │                                                                     │
 │  GX16-5                                                             │
 │  ┌─────┐     F1  2A              L1  47µH/3A                       │
 │  │  2  ├────┬──[═══]──┬─────────[~~~~]──┬──────── +5V_CLEAN ──►   │
 │  │     │    │         │                 │          Barrier Strip    │
 │  │     │    │        C1a 470µ/25V     C1b 100n    (to breakout,     │
 │  │     │    │         │                 │          front panel)     │
 │  │     │    │         ├─────────────────┤                           │
 │  │  1  ├────┼─────────┼── GND_5V ──────┤          GND ──►          │
 │  │     │    │                                              Barrier  │
 │  │     │    │     F2  500mA       L2  100µH/1.5A          Strip     │
 │  │  3  ├────┼────[═══]──┬─────────[~~~~]──┬──── +15V_CLEAN ──►    │
 │  │     │    │           │                 │                         │
 │  │     │    │          C2a 220µ/35V     C2b ┐                       │
 │  │     │    │           │                 │  ├─ 100n                │
 │  │     │    │           ├─────────────────┤  ├─ 10µ MLCC            │
 │  │     │    │           │                 │  │                      │
 │  │     │    │     F3  500mA       L3  100µH/1A                     │
 │  │  4  ├────┼────[═══]──┬─────────[~~~~]──┬──── -15V_CLEAN ──►    │
 │  │     │    │           │                 │                         │
 │  │     │    │          C3a 220µ/35V     C3b ┐                       │
 │  │     │    │           │                 │  ├─ 100n                │
 │  │     │    │           │                 │  ├─ 10µ MLCC            │
 │  │     │    │           │       ┌─────────┤  │                      │
 │  │  5  ├────┼───────────┴───────┼─────────┴──┘     SHIELD ──►      │
 │  └─────┘    │                   │                  Chassis lug      │
 │             │     ┌─────────────┘                                   │
 │             │     │                                                 │
 │             │     ▼  STAR GROUND (single point, this board)         │
 │             │  ┌──────┐                                             │
 │             └──┤  ●   ├── to chassis earth bolt (if earthed)        │
 │                └──────┘                                             │
 │                                                                     │
 │  BARRIER STRIP (output side)                                        │
 │  ┌──────────┬──────────┬──────────┬──────────┬──────────┐          │
 │  │ +5V_OUT  │ GND      │ +15V_OUT │ -15V_OUT │ SHIELD   │          │
 │  │ →breakout│          │ →cards   │ →cards   │          │          │
 │  └──────────┴──────────┴──────────┴──────────┴──────────┘          │
 │                                                                     │
 └─────────────────────────────────────────────────────────────────────┘
```

### Per-Rail Filter Design

```
  Vin ───[ FUSE ]───┬─── L ───┬────── Vout (clean)
                    │         │
                   Cbulk     CHF
                    │         │
                   GND       GND
```

**How it works:**
- **Fuse**: overcurrent protection, sized ~1.5× max expected load
- **Cbulk** (electrolytic): bulk energy storage, catches low-frequency ripple (100/120Hz rectifier ripple + switching fundamental ~25–65kHz)
- **L**: series inductor, blocks high-frequency switching noise (fc ≈ 1kHz with Cbulk)
- **CHF** (MLCC pair): ceramic bypass for MHz-range ringing from the switching MOSFET edges

| Parameter | +5V Rail | +15V Rail | -15V Rail |
|-----------|----------|-----------|-----------|
| Max load current | ~700mA (ESP32 peak + LEDs) | ~350mA (4ch preamp) | ~350mA (4ch preamp) |
| Fuse | **2A** slow-blow (5×20mm) | **500mA** slow-blow | **500mA** slow-blow |
| L (inductor) | **47µH, 3A**, 0.05Ω DCR max | **100µH, 1.5A**, 0.15Ω DCR max | **100µH, 1A**, 0.2Ω DCR max |
| Cbulk (electrolytic) | **470µF / 25V**, low-ESR (<0.1Ω) | **220µF / 35V**, low-ESR (<0.15Ω) | **220µF / 35V**, low-ESR (<0.15Ω) |
| CHF (ceramic) | **100nF X7R** ∥ **10µF X7R** | **100nF X7R** ∥ **10µF X7R** | **100nF X7R** ∥ **10µF X7R** |
| Rbleed (discharge) | **1kΩ / 0.5W** (across Cbulk) | **2.2kΩ / 0.25W** | **2.2kΩ / 0.25W** |
| fc (cutoff) | ~1.07 kHz | ~1.07 kHz | ~1.07 kHz |
| Attenuation @ 50kHz | ~-68 dB | ~-68 dB | ~-68 dB |
| Attenuation @ 500kHz | ~-108 dB | ~-108 dB | ~-108 dB |

### Bill of Materials

| Qty | Ref | Part | Value / Spec | Mfr / P/N (example) | Notes |
|-----|-----|------|-------------|---------------------|-------|
| 1 | — | GX16-5 chassis + cable pair | 5-pin aviation | AliExpress "GX16-5 connector" | Male on PSU cable, female on enclosure |
| 1 | F1 | Fuse, 5×20mm | 2A slow-blow | Littelfuse 0215002 | +5V rail |
| 1 | F2 | Fuse, 5×20mm | 500mA slow-blow | Littelfuse 0215.500 | +15V rail |
| 1 | F3 | Fuse, 5×20mm | 500mA slow-blow | Littelfuse 0215.500 | -15V rail |
| 3 | — | Fuse holder, PCB-mount | 5×20mm | AliExpress "5x20 fuse holder PCB" | Or panel-mount if preferred |
| 1 | L1 | Shielded power inductor | 47µH, 3A, 0.05Ω | Bourns SRR1260-470M | +5V |
| 1 | L2 | Shielded power inductor | 100µH, 1.5A, 0.15Ω | Bourns SRR1260-101M | +15V |
| 1 | L3 | Shielded power inductor | 100µH, 1A, 0.2Ω | Bourns SRR7045-101M | -15V |
| 1 | C1a | Al electrolytic, low-ESR | 470µF, 25V | Panasonic EEU-FM1E471 | +5V bulk |
| 2 | C2a,C3a | Al electrolytic, low-ESR | 220µF, 35V | Panasonic EEU-FM1V221 | ±15V bulk |
| 3 | — | MLCC X7R | 100nF, 50V | Any (0805 or 1206) | One per rail |
| 3 | — | MLCC X7R | 10µF, 25V | Murata GRM31CR71E106K | One per rail, 1206 |
| 1 | R1 | Metal film | 1kΩ, 0.5W | Any | Bleed C1a on power-down |
| 2 | R2,R3 | Metal film | 2.2kΩ, 0.25W | Any | Bleed C2a, C3a |
| 1 | — | Barrier strip, 5-position | 15A, pitch 8-10mm | AliExpress "5 position barrier strip" | Output distribution |
| 1 | — | Chassis earth bolt + lug | M4 or M5 | Hardware store | Star ground tie point |
| 1 | — | Perfboard | 50×70mm or larger | AliExpress "prototype perfboard" | Or custom PCB |
| — | — | Hookup wire, 18-22 AWG | Stranded, various colors | — | Red=+5V, yellow=+15V, blue=-15V, black=GND |
| — | — | Heat shrink tubing | Assorted sizes | — | Insulate connections |

### Optional: Common-Mode Choke (CMC) Front-End

```
PSU cable ──┬── CMC ──┬── (to per-rail LC filters above)
            │         │
           Cy1       Cy2
            │         │
          Chassis   Chassis
```

| Component | Value |
|-----------|-------|
| CMC | 2× 3.3mH, 3A common-mode choke (e.g. Bourns SRF0905-3R3M) |
| Cy1, Cy2 | 2.2nF Y1-class safety capacitor, 250VAC rated |

Add this **before** the per-rail filters if switching noise is still audible after the LC stage. Mount on the same board.

### Physical Layout (on 50×70mm perfboard)

```
  ┌──────────────────────────────────────────────┐
  │  [GX16-5]                                   │
  │  chassis mount                               │
  │  on rear panel                               │
  │      │                                       │
  │      │ 5 wires (keep twisted pairs:           │
  │      │ +5V/GND, +15V/GND, -15V/GND)          │
  │      │                                       │
  │  ┌───┴──────────────────────────────────┐    │
  │  │  F1  [═══]  L1  [~~~~]  C1a  [===]  │    │
  │  │      2A     47µH         470µF       │    │
  │  │  F2  [═══]  L2  [~~~~]  C2a  [===]  │    │
  │  │     500mA   100µH        220µF       │    │
  │  │  F3  [═══]  L3  [~~~~]  C3a  [===]  │    │
  │  │     500mA   100µH        220µF       │    │
  │  │                        ★ STAR GND    │    │
  │  └──────────────────────────────────────┘    │
  │      │                                       │
  │  [Barrier Strip]                             │
  │  ┌────┬────┬────┬────┬────┐                  │
  │  │+5V │GND │+15V│-15V│SHD │                  │
  │  └────┴────┴────┴────┴────┘                  │
  └──────────────────────────────────────────────┘
```

### Wiring Rules

1. **Twist pairs** from GX16 to filter board: +5V/black, +15V/black, -15V/black — one black return per rail, even though they share GND at the star point
2. **Star ground** at a single pad/turret on the filter board. All three rail returns, the GX16 GND pin, the barrier strip GND, and the chassis lug all meet HERE and nowhere else
3. **Keep traces short** — the filter board should sit within 10cm of the GX16 connector
4. **Ferrules on barrier strip wires** — stranded wire under screw terminals needs ferrules or tinned ends
5. **No daisy-chaining grounds** — each load's GND wire runs individually back to the barrier strip

### Startup & Safety

- **Verify all rails unloaded** with a multimeter before connecting any cards
- **Fuse each rail** — a short on one card's +15V rail shouldn't take down the 5V logic
- **The 5V rail's 4A capacity** can start a fire before the PSU's internal protection kicks in — the 2A fuse is essential
- **Bleed resistors** (R1-R3) drain the electrolytics to safe voltage in ~2-3 seconds after power-off

### Decision Log
- 2026-08-05: Power supply kept external to 1U enclosure (noise isolation)
- 2026-08-05: PSU model: T-50C confirmed
- 2026-08-05: LC filter design completed — 3-stage (fuse → L → Cbulk ∥ CHF), fc≈1kHz, -68dB @ 50kHz
- 2026-08-05: Star ground topology chosen; CMC optional upgrade path identified
