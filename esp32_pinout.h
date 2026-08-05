/**
 * MP4RC Preamp — ESP32 + ST7735S TFT Pinout
 *
 * 1x 1.8" ST7735S 128x160 TFT (SPI), 4x ADC audio metering,
 * 4x rotary encoders, 4x HPF switch inputs, 4x per-channel clip LEDs,
 * 1x soft clip drive, 2x channel link drive (DG411),
 * 1x MCP23017 (interrupt-driven) + TCA9548A mux / PCA9306 level shifting
 * for the 5V DIN-card I2C domain moved here from the DIN96 breakout.
 *
 * I/O: 21 ESP32 pins + 16 expander = 37 total
 */

// ================================================================
// I/O MAP — every pin has a stated direction.
// Full control loops (input → action → actuator) are in the table
// further down. Card-side actuation paths confirmed 2026-08-04 —
// see the CONFIRMED footnotes in the control-loop table.
// ================================================================
// PIN            DIR   FUNCTION
// -------------- ---   ------------------------------------------
// 23             OUT   TFT MOSI (SPI)
// 18             OUT   TFT SCK  (SPI)
//  5             OUT   TFT CS   (SPI) — strapping pin, idles HIGH: OK
// 17             OUT   TFT DC
// 16             OUT   TFT RST
// 21             I2C   SDA — 3.3V local bus
// 22             I2C   SCL — 3.3V local bus
// 25             IN    MCP23017 INTA (Port A interrupt, active-low OD)
// 26             IN    MCP23017 INTB (Port B interrupt, active-low OD)
// 27             OUT   Clip LED ch1 (LED + ~1k to GND)
// 19             OUT   Clip LED ch2
//  2             OUT   Clip LED ch3 — strapping: LED pulls LOW = safe
// 15             OUT   Clip LED ch4 — strapping: LED pulls LOW = safe
//  4             OUT   Soft clip drive → audio-path switch
// 13             OUT   Ch1+2 link → DG411 (HIGH = linked)
// 14             OUT   Ch3+4 link → DG411 (HIGH = linked)
// 32             OUT   TCA9548A RESET (recover wedged downstream bus)
// 36             IN    ADC ch1 envelope (ADC1, input-only)
// 37             IN    ADC ch2 envelope
// 38             IN    ADC ch3 envelope
// 39             IN    ADC ch4 envelope
// -------------- ---   ------------------------------------------
// 33             —     spare (output-capable)
// 34,35          —     spare (INPUT-ONLY, no internal pull-ups)
// 12             —     RESERVED, do not use — see strapping notes
// ================================================================

// ================================================================
// ST7735S 1.8" TFT — SPI (5V-tolerant module, level shifter on board)
// 128x160 full color
// ================================================================
#define PIN_TFT_MOSI    23   // OUT — SDA / MOSI
#define PIN_TFT_SCK     18   // OUT — SCL / SCK
#define PIN_TFT_CS       5   // OUT — CS
#define PIN_TFT_DC      17   // OUT — DC / RS
#define PIN_TFT_RST     16   // OUT — RESET
// Backlight → +3.3V via 10Ω (always on; PWM dimming would need a free
// output — GPIO 33 is the only candidate)

// ================================================================
// I2C — 3.3V LOCAL BUS (SDA 21 / SCL 22)
// 4.7k pull-ups to 3.3V, 400kHz local
// ================================================================
#define PIN_I2C_SDA     21
#define PIN_I2C_SCL     22

// Bus map:
//   ESP32 ──┬── MCP23017 @ 0x20 (A0-A2→GND)  INTA→25, INTB→26
//           ├── TCA9548A @ 0x70 (A0-A2→GND), RESET→GPIO32
//           │     ├─ CH0 ── PCA9306 ──┐
//           │     ├─ CH1 ── PCA9306 ──┼── 5V jumper cables ── DIN cards
//           │     ├─ CH2 ── PCA9306 ──┤    (native 5V I2C, 100kHz,
//           │     └─ CH3 ── PCA9306 ──┘     4.7k–10k pull-ups to 5V/run)
//           └── TCA9548A @ 0x71 (optional 2nd mux, strap A0) if >4 cards
//
// PCA9306 (not bare BSS138): purpose-built I2C level shifter, handles
// rise times properly. Drop mux-channel transactions to 100kHz — I2C
// over jumper cable doesn't like fast edges. Mux RESET on GPIO lets
// firmware un-wedge a downstream bus without a power cycle.
#define PIN_MUX_RESET   32   // OUT — TCA9548A RESET

// ================================================================
// MCP23017 INTERRUPTS — do NOT poll quadrature over I2C.
// Encoders miss steps when polled; wire INTA/INTB and latch on change.
// ================================================================
#define PIN_MCP_INTA    25   // IN — Port A (encoder quadrature)
#define PIN_MCP_INTB    26   // IN — Port B (push + HPF)
// Config: IOCON.MIRROR=0 (separate INT pins), IOCON.ODR=1 (open-drain,
// active-low), GPINTEN=0xFFFF, INTCON=0x0000 (interrupt-on-change vs
// previous pin state). On falling edge: read INTCAPA/INTCAPB (latching
// read clears the interrupt), then run the per-channel encoder state
// machine + push timing in firmware. Debounce 2–5ms.

// ================================================================
// MCP23017 (0x20) — all front panel controls (16/16)
// ================================================================
// Port A: encoder quadrature (A+B per channel) — ALL INPUTS
#define MCP_ENC1_A       0
#define MCP_ENC1_B       1
#define MCP_ENC2_A       2
#define MCP_ENC2_B       3
#define MCP_ENC3_A       4
#define MCP_ENC3_B       5
#define MCP_ENC4_A       6
#define MCP_ENC4_B       7

// Port B: encoder push + HPF — ALL INPUTS
#define MCP_ENC1_SW      8   // Ch1 push — gestures below
#define MCP_ENC2_SW      9   // Ch2 push
#define MCP_ENC3_SW     10   // Ch3 push
#define MCP_ENC4_SW     11   // Ch4 push
#define MCP_HPF1        12   // Ch1 HPF switch input — see control loop
#define MCP_HPF2        13   // Ch2 HPF switch input
#define MCP_HPF3        14   // Ch3 HPF switch input
#define MCP_HPF4        15   // Ch4 HPF switch input

// ================================================================
// CONTROL LOOPS — input → firmware action → actuator / feedback
// ================================================================
// CONTROL       INPUT                  FIRMWARE ACTION        ACTUATOR / FEEDBACK
// -----------   --------------------   --------------------   --------------------------
// Gain ch N     rotate ENCn (Port A)   encoder state machine, I2C cmd → card via mux CHn;
//                                      update gainDb[N]       TFT gain readout (+12dB)
// Mic/Line ch N short-press ENCn_SW    toggle mode[N]         I2C cmd → card via mux CHn →
//                                                             on-card shift reg + relay; *
//                                                             TFT MIC/LINE label
// Peak reset N  double-tap ENCn_SW     clear peakHold[N]      local only — peak tick +
//                                                             numeric readout clear
// Page cycle    long-press any SW      next page              TFT Meters→Status→Settings
// Link ch1+2    chord ENC1+ENC2 ≥1s    toggle link12          GPIO13 → DG411;
//                                                             LNK● on rows 1+2
// Link ch3+4    chord ENC3+ENC4 ≥1s    toggle link34          GPIO14 → DG411;
//                                                             LNK● on rows 3+4
// HPF ch N      physical panel switch  read MCP_HPFn; send    I2C cmd → card via mux CHn →
//               input (front panel)    I2C cmd on change      on-card shift reg + relay **
//                                                             switches the analog HPF
//                                                             network; TFT shows state
// Soft clip     Settings page toggle   toggle softClip        GPIO4 → audio-path switch;
//                                                             TFT state
// Clip LED ch N (firmware)             envelope ≥ clip        GPIO27/19/2/15, latched ~1s;
//                                      threshold → latch      + latched marker on ch bar
// Settings nav  ENC1 while on          rotate = move cursor,  TFT cursor + hint line;
//               Settings page          short-press = select,  long-press = exit to Meters
//                                      long-press = exit
//
// *  CONFIRMED 2026-08-04 (D19M PROJECT_SUMMARY.md control table):
//    MIC/LINE = "I2C → Shift Reg", relay-based — the shift register and
//    relay live ON THE MP4RC CARD; this board only originates the command.
// ** CONFIRMED 2026-08-04 (same table): HPF = "I2C → Shift Reg"
//    (-3dB @ 75Hz, 12dB/oct) — an on-card analog HPF network switched by
//    a shift-register-driven relay. The front-panel HPF switch is an
//    INPUT only; firmware must send the I2C command on state change AND
//    at boot / after card reset — the card can't see the switch.

// ================================================================
// ESP32 DIRECT GPIO — OUTPUTS
// ================================================================
#define PIN_SOFTCLIP     4   // OUT — global soft clip drive. This same
                             // logic signal also feeds the dedicated
                             // soft-clip BEZEL LED (display decision #4)
                             // via a transistor/buffer — don't hang the
                             // LED directly on the analog-switch line.
#define PIN_LINK_12     13   // OUT — Ch1+2 link → DG411 (HIGH = linked)
#define PIN_LINK_34     14   // OUT — Ch3+4 link → DG411 (HIGH = linked)

// Per-channel clip LEDs (resolves the shared-vs-per-channel question:
// per-channel — a shared LED can't say which of 4 channels clipped).
#define PIN_CLIP_LED1   27   // OUT — LED + ~1k to GND
#define PIN_CLIP_LED2   19   // OUT
#define PIN_CLIP_LED3    2   // OUT — strapping pin, see notes (safe)
#define PIN_CLIP_LED4   15   // OUT — strapping pin, see notes (safe)

// ================================================================
// ADC — audio envelope 0-3.3V (precision rectifier → peak detect)
// ================================================================
#define PIN_ADC_CH1     36   // IN — ADC1 (works with radio, unlike ADC2)
#define PIN_ADC_CH2     37   // IN — input-only pin
#define PIN_ADC_CH3     38   // IN
#define PIN_ADC_CH4     39   // IN
// Noise: radios (WiFi/BT) never enabled in normal operation — kills RF
// hash near the rectifiers and saves >100mA. RC filter (10Ω + 100µF +
// 100nF) between the 3.3V rail and the envelope front-end supply; keep
// ADC traces short and clear of SPI/I2C. Use esp_adc_cal for the
// reading → dBFS conversion. Sample on a fixed timer (~30fps UI rate);
// peak-hold decay in firmware.

// ================================================================
// STRAPPING PINS — boot constraints (ESP32 classic)
// ================================================================
// GPIO 2   (Clip LED 3)  must be LOW/floating at boot → LED+R to GND
//                        holds it low: SAFE.
// GPIO 15  (Clip LED 4)  LOW at boot silences boot log → LED+R to GND:
//                        SAFE (and quieter boot).
// GPIO 5   (TFT CS)      strapping; CS idles HIGH via pull-up: SAFE.
// GPIO 12  RESERVED — must be LOW at boot (sets flash voltage). Do not
//          wire anything that could pull it up. Left unused.
// GPIO 0   unused — boot-mode strap; leave alone.
// GPIO 34/35 input-only, NO internal pull-ups — external pull-ups
//          required if ever used.

// ================================================================
// TFT LAYOUT (128x160 portrait) — no footer; see display_mockup.html
// ================================================================
//  ┌──────────────────────────┐
//  │      MP4RC PREAMP        │  title 13px (1px rule folded in)
//  │ 1 ████████████▌▏  +12dB  │  bar row 18px: 80px bar,
//  │   MIC  HPF+ LNK·   -6.0  │  status row 11px, level right
//  │ 2 ██████▌▏        +24dB  │  green→amber→red by headroom
//  │   MIC  HPF+ LNK·  -12.0  │  ▏ = peak-hold tick on bar
//  │ 3 ███████████████▌ +6dB  │
//  │   LINE HPF- LNK●   -3.0  │
//  │ 4 ████▌▏          +18dB  │
//  │   MIC  HPF+ LNK·  -18.0  │
//  └──────────────────────────┘
//  title 13px + 4 × 36px channel rows + 3px slack = 160px

// ================================================================
// ENCODER PUSH GESTURES (per channel, unless noted)
// ================================================================
// Short press (<500ms):          Mic/Line toggle
// Long press (>1s):              cycle TFT page (Meters/Status/Settings)
// Double-tap (<400ms apart):     reset peak hold for that channel
// Chord ENC1+ENC2, hold ≥1s:     toggle link 1+2 → GPIO13
// Chord ENC3+ENC4, hold ≥1s:     toggle link 3+4 → GPIO14
//   (chord = both pushes down within a 150ms window of each other;
//    pair-chord maps naturally onto the pair being linked, and the
//    solo gestures were all already assigned)
// Settings page: ENC1 rotate = cursor, short-press = select/toggle,
//                long-press = exit to Meters

// ================================================================
// SUMMARY
// ================================================================
// ESP32 used:  5(SPI) + 2(I2C) + 2(INT) + 4(clip LED) + 1(softclip)
//              + 2(link) + 1(mux reset) + 4(ADC) = 21
// MCP23017:    8(enc) + 4(push) + 4(hpf) = 16/16 (FULL)
// TOTAL:       37 I/O
// FREE:        GPIO 33 (out), 34/35 (input-only)
// RESERVED:    GPIO 12 (boot strapping — flash voltage)
