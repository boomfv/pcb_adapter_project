# MP4RC Preamp — ESP32 Front-Panel Adapter

Front-panel controller for the MP4RC preamp: 1x ST7735S 1.8" TFT, 4x rotary
encoders (mic/line + gain), 4x HPF, 2x channel link, 1x soft clip, 4x ADC
audio metering. Houses in a 19" 1U rack enclosure. Separate board from the
DIN96 breakout (`MP4RC_KiCad/DIN96_Breakout`) — this board takes the DIN
card's native 5V-side I2C over a jumper cable and does its own level
shifting/multiplexing here, per the 2026-08-04 decision to move the
TCA9548A muxes and level shifter off the breakout board.

## Status

| Area | Status |
|---|---|
| I/O map (`esp32_pinout.h`) | Done — 21 ESP32 pins + 16 via MCP23017 = 37 I/O; all directions + control loops documented |
| Display layout (Meters/Status/Settings pages) | Done — see below; mockup committed in-repo (`display_mockup.html`) |
| I2C level shifter + TCA9548A integration | Designed — bus diagram + pin assignments below; not yet in a schematic |
| Power / noise plan | Done — see below (linear 3.3V, radios off, ADC filtering) |
| Flashing | Planned — internal USB-serial header + OTA mode |
| 1U rack enclosure (`rack_box.scad` + STLs) | Drafted — **known geometry errors, needs rework** (see Open Items) |
| PCB layout | Not started |
| Firmware | Not started |

## Hardware I/O (`esp32_pinout.h`)

Every pin has a stated direction, and every control has a full
input → firmware → actuator loop documented in the header's control-loop
table. Summary:

- **TFT (SPI, out)**: MOSI 23, SCK 18, CS 5, DC 17, RST 16. Backlight → +3.3V via 10Ω.
- **I2C (3.3V local bus)**: SDA 21, SCL 22 → MCP23017 @ 0x20 + TCA9548A @
  0x70 (+ spare @ 0x71). 4.7k pull-ups to 3.3V, 400kHz local.
- **MCP23017** (16/16 used): Port A = 4x encoder quadrature (A+B). Port B =
  4x encoder push + 4x HPF switch inputs. **INTA → GPIO 25, INTB → GPIO 26**
  (in) — interrupt-on-change with `INTCAP` latching reads. No blind polling
  of quadrature over I2C; encoders miss steps when polled.
- **Per-channel clip LEDs (out)**: GPIO 27/19/2/15, LED + ~1k to GND.
  Resolves the shared-vs-per-channel open item: per-channel, because on a
  4-channel preamp a shared LED can't say which channel clipped. Firmware
  latches ~1s when a channel's envelope hits the clip threshold; the bar
  shows a latched marker too.
- **ESP32 direct GPIO (out)**: soft clip drive 4, ch1+2 link → DG411 13,
  ch3+4 link → DG411 14. **TCA9548A RESET → GPIO 32** (un-wedge a
  downstream bus without power-cycling).
- **ADC (in)**: 4x channel envelope/peak detect, GPIO 36/37/38/39 (ADC1 —
  correct choice; ADC2 conflicts with the radio).
- **Link inputs**: chord press — ENC1+ENC2 pushed together ≥1s toggles link
  1/2; ENC3+ENC4 toggles link 3/4. Solo encoder gestures were all spoken
  for; the pair-chord maps naturally onto the pair being linked.
- **Strapping pins**: 2/15 drive LEDs to GND (holds them LOW at boot —
  safe). GPIO 5 (TFT CS) idles HIGH — fine. **GPIO 12 reserved/unused**
  (must be LOW at boot — sets flash voltage). GPIO 34/35 input-only, no
  internal pull-ups.
- **Free GPIO**: 33 (out), 34/35 (input-only). **Reserved**: 12.

## I2C architecture (level shifting + muxing)

Two I2C domains: the 3.3V local bus on ESP32 SDA21/SCL22, and the 5V
DIN-card domain reached per mux channel through a PCA9306 level shifter:

```
ESP32 (3.3V)                                   5V domain
SDA21/SCL22 ──┬── MCP23017 @0x20 (INTA→25, INTB→26)
              ├── TCA9548A @0x70 (RESET→GPIO32, A0-A2→GND)
              │     ├─ CH0 ── PCA9306 ──┐
              │     ├─ CH1 ── PCA9306 ──┼── jumper cables ── DIN cards
              │     ├─ CH2 ── PCA9306 ──┤    (native 5V I2C)
              │     └─ CH3 ── PCA9306 ──┘
              └── TCA9548A @0x71 (optional 2nd mux, strap A0) — if >4 cards
```

- **PCA9306**, not bare BSS138 — purpose-built I2C level shifter, handles
  rise times properly.
- 400kHz on the local bus; **100kHz on mux-channel transactions** — I2C
  over jumper cable doesn't like fast edges.
- Pull-ups: 4.7k to 3.3V local; 4.7k–10k to 5V per cable run (by length).
- Mux RESET on GPIO 32; address strapping A0–A2 documented in the header.
- Channel-to-card mapping TBD once card population is final.
- **Breakout handoff (verified against the `DIN96_Breakout` PCB,
  2026-08-04)**: per card, a 4-wire jumper taps the `B3_SCL` / `C3_SDA`
  3-pin rails (5V-side I2C), the `P5V_BUS` rail (+5V), and the `GND_BUS`
  rail (DGND — the card's I2C return; do NOT use `MGND_BUS` or
  `AGND_BUS` here). Power this board from ONE breakout's `P5V_BUS`;
  don't parallel multiple breakouts' 5V rails. The `A3_SYNC` rail is
  available if a sync line is ever needed.

## Power & noise

- 5V in from the DIN jumper cable → **linear** 3.3V regulator, ≥600mA
  (ESP32 TX peaks ~500mA). No switching regulator near the envelope
  detectors.
- RC filter (10Ω + 100µF + 100nF) between the 3.3V rail and the
  ADC/envelope front-end supply; ADC traces short and clear of SPI/I2C.
- **WiFi/BT radios disabled in firmware** during normal operation — kills
  RF hash near the precision rectifiers and saves >100mA. Radios only
  come up in OTA update mode (below).

## Flashing

- Internal 6-pin USB-serial header (EN/IO0/TX/RX/3V3/GND) for bench
  flashing and service.
- **OTA update mode** entered from the Settings page: temporarily enables
  WiFi + ArduinoOTA for in-rack updates in the sealed 1U box; radios off
  again on exit.

## Display design — 128×160 ST7735S, portrait

Mockup: **`display_mockup.html` in this repo** — canvas-rendered from the
exact row math below, with Meters/Status/Settings pages and simulated
meters. (Original interactive draft:
[claude.ai artifact](https://claude.ai/code/artifact/73134e2f-17aa-457a-9028-b87a4f4b9ebb)
— superseded by the in-repo file so the mockup is version-controlled.)

**Row budget (must total ≤160px):**

| Row | Height | Notes |
|---|---|---|
| Title | 13px | "MP4RC PREAMP", 1px rule folded in |
| Channel 1–4 | 36px each (144px) | bar row (18px) + status row (11px) + padding |
| Margin | 3px | unused, kept as slack |
| **Total** | **160px** | |

**Per-channel bar row (18px):** channel number, 80px-wide level bar
(green→amber→red by headroom, −40dBFS…0dBFS), a bright peak-hold tick drawn
on the bar itself, live gain readout right-aligned (e.g. `+12dB`).

**Per-channel status row (11px):** MIC (green) / LINE (cyan) mode label,
`HPF+`/`HPF-`, `LNK●`/`LNK·`, numeric level right-aligned.

**Decisions made this session:**
1. Original draft overflowed the 160px screen (164px+); fixed by dropping
   the footer entirely and widening channel rows instead.
2. Added a live **gain readout** per channel — the encoders set gain, but
   nothing on the original mockup showed the value.
3. Added a **peak-hold tick** on the bar (not just a number), matching the
   "double-tap resets peak hold" behavior already implied by the pinout
   header's encoder comments.
4. **Soft clip moved off-screen to a dedicated bezel LED** (user's call) —
   more legible than 6pt footer text, and freed the footer row entirely for
   the taller channel rows above.
5. Removed the `fps` counter from the footer (was a dev artifact, not
   something an end user needs) — moot now that the footer is gone, but
   keep any dev/debug readouts behind a `#ifdef DEBUG`, not on the shipped UI.
6. **Settings-page input**: on the Settings page, encoder 1 is repurposed —
   rotate = move cursor, short-press = toggle/select, long-press = exit
   back to Meters. Modal reassignment, with a hint line drawn on the page.
7. **Clip LEDs are per-channel** (GPIO 27/19/2/15), latched ~1s in
   firmware, plus a latched marker on that channel's bar. See I/O section.
8. **Link toggle input = pair-chord**: ENC1+ENC2 (or ENC3+ENC4) pushed
   together ≥1s. All solo encoder gestures were already assigned.

## Open items

- ~~Confirm the Mic/Line actuation path~~ **RESOLVED 2026-08-04**
  (verified via Claude CLI against the D19M `PROJECT_SUMMARY.md` control
  table): MIC/LINE = "I2C → Shift Reg", relay-based — the shift register
  and relay live ON the MP4RC card; this board only originates the
  command through the mux. No local outputs needed.
- ~~Confirm HPF is a direct-wired analog switch~~ **RESOLVED 2026-08-04**
  (same source): HPF = "I2C → Shift Reg" (-3dB @ 75Hz, 12dB/oct) —
  on-card analog HPF network switched by a shift-register-driven relay.
  The front-panel HPF switch is an INPUT only; firmware must send the
  I2C command on state change AND at boot / after card reset (the card
  can't see the switch). The main `MP4RC.kicad_sch` still shows the
  pre-move ESP32/PCA9306 placement and needs its own cleanup pass.
- **Cross-project: DIN96_Breakout gerbers are NOT fab-ready.** The
  2026-08-04 19:26 `DIN96_Breakout_Gerbers.zip` matches a DRC report
  with 448 errors (174 `tracks_crossing`, incl. real same-layer shorts
  like MGND_BUS↔GND_BUS). Run the Freerouting cleanup pass and re-export
  before sending anything to fab. (Confirmed with Claude CLI.)
- **Enclosure geometry rework before any fit check.** Known errors from
  review: trays total 482.6mm (full panel width) but the rail opening is
  ~450mm — body must be ≤ ~449mm with ears making up the difference to
  482.6; `HOLE_SPACING = 465` is defined but never used, so ear slots
  won't land on the rails; body is exactly 44.45mm tall (needs ~1mm
  clearance vs. the 1U rail pitch); ears overlap trays in `assembly()`;
  and there are **no front/rear panels yet** — no TFT cutout, encoder
  holes, LED holes, or cable entry. Fix geometry first, then verify fit
  against this board's footprint, TFT window, and encoder spacing.
- **Mux channel-to-card mapping** once card population is final.
- **Peak-hold / clip-latch timing constants** (hold time, decay rate,
  clip threshold in dBFS) — pick during firmware bring-up, document here.

## Next steps

1. ~~Confirm actuation paths (Mic/Line, HPF)~~ — done: both are I2C →
   shift-reg + relay on the card; this board sends commands only.
2. Schematic: ESP32 + MCP23017 (with INTs) + TCA9548A + PCA9306s + LDO +
   front-panel connector. Consider making the front panel itself a PCB
   that encoders/TFT/LEDs solder to — kills most chassis wiring.
3. Firmware prototype on a dev board, in order: display pages with
   synthetic meter data → MCP23017 interrupt-driven encoders → ADC
   envelope + peak hold → control outputs.
4. Enclosure geometry rework (see Open Items), then fit check.
5. PCB layout, then a panel-PCB/case co-design pass.
