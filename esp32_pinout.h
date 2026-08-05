/**
 * MP4RC Preamp — ESP32 + ST7735S TFT Pinout
 * 
 * 1x 1.8" ST7735S 128x160 TFT (SPI), 4x ADC audio metering,
 * 4x rotary encoders (push = Mic/Line, rotate = gain),
 * 4x HPF, 1x soft clip, 2x channel link — 1x MCP23017 + direct GPIO
 * 
 * I/O: 14 ESP32 pins + 16 expander = 30 total
 */

// ================================================================
// ST7735S 1.8" TFT — SPI (you have level shifter)
// 128x160 full color
// ================================================================
#define PIN_TFT_MOSI    23   // SDA / MOSI
#define PIN_TFT_SCK     18   // SCL / SCK
#define PIN_TFT_CS       5   // CS
#define PIN_TFT_DC      17   // DC / RS
#define PIN_TFT_RST     16   // RESET
// Backlight → +3.3V via 10Ω (always on, or PWM on free GPIO)

// ================================================================
// I2C — 1x MCP23017 (0x20, all address pins to GND)
// ================================================================
#define PIN_I2C_SDA     21
#define PIN_I2C_SCL     22

// ================================================================
// MCP23017 (0x20) — all front panel controls (16/16)
// ================================================================
// Port A: encoder quadrature (A+B per channel)
#define MCP_ENC1_A       0
#define MCP_ENC1_B       1
#define MCP_ENC2_A       2
#define MCP_ENC2_B       3
#define MCP_ENC3_A       4
#define MCP_ENC3_B       5
#define MCP_ENC4_A       6
#define MCP_ENC4_B       7

// Port B: encoder push + HPF
#define MCP_ENC1_SW      8   // Ch1 push = toggle Mic/Line
#define MCP_ENC2_SW      9   // Ch2 push = toggle Mic/Line
#define MCP_ENC3_SW     10   // Ch3 push = toggle Mic/Line
#define MCP_ENC4_SW     11   // Ch4 push = toggle Mic/Line
#define MCP_HPF1        12   // Ch1 HPF
#define MCP_HPF2        13   // Ch2 HPF
#define MCP_HPF3        14   // Ch3 HPF
#define MCP_HPF4        15   // Ch4 HPF

// ================================================================
// ESP32 direct GPIO
// ================================================================
#define PIN_SOFTCLIP     4   // Global soft clip
#define PIN_LINK_12     13   // Ch1+2 link → DG411 (HIGH = linked)
#define PIN_LINK_34     14   // Ch3+4 link → DG411 (HIGH = linked)

// ================================================================
// ADC — audio envelope 0-3.3V (precision rectifier → peak detect)
// ================================================================
#define PIN_ADC_CH1     36
#define PIN_ADC_CH2     37
#define PIN_ADC_CH3     38
#define PIN_ADC_CH4     39

// ================================================================
// TFT LAYOUT (128x160 portrait)
// ================================================================
//  ┌──────────────────────────┐
//  │    MP4RC PREAMP          │  title 10px
//  │──────────────────────────│
//  │ 1 ████████████████▌  -6  │  ch bars 28px each
//  │ 2 ██████████▌      -12   │  green→orange→red gradient
//  │ 3 ██████████████████▌ -3 │  peak dBFS right-aligned
//  │ 4 ██████▌         -18   │
//  │──────────────────────────│
//  │ 1 MIC  HPF+  LNK·        │  status 8px per ch
//  │ 2 MIC  HPF+              │  MIC=green LINE=cyan
//  │ 3 LINE HPF-  LNK●        │  HPF+/HPF-  LNK●/LNK·
//  │ 4 MIC  HPF+              │
//  │──────────────────────────│
//  │  SOFT CLIP: OFF  30fps  │  footer 10px
//  └──────────────────────────┘

// ================================================================
// ENCODER PUSH
// ================================================================
// Short press (<500ms):  Mic/Line toggle
// Long press (>1s):      cycle TFT page (meters/status/settings)
// Double-tap:            reset peak hold for that channel

// ================================================================
// SUMMARY
// ================================================================
// ESP32 used:  5(SPI) + 2(I2C) + 4(ADC) + 1(softclip) + 2(link) = 14
// MCP23017:    8(enc) + 4(push) + 4(hpf) = 16/16 (FULL)
// TOTAL:       30 I/O
// FREE ESP32:  GPIO 2,12,15,19,25-27,32-35 (~11 available)
