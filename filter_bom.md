# Power Filter BOM — MP4RC Preamp

> **STATUS 2026-08-05 — DISCRETE LC STAGE SUPERSEDED.** The per-rail
> discrete LC filters below (L1–L3, C1a–C3a, CHF MLCCs, bleed resistors)
> were replaced by **3× pre-made 2A AliExpress LC boards** — ordered
> 2026-08-05, listing
> [1005005534477711](https://www.aliexpress.com/item/1005005534477711.html).
> **Live doc: `power_supply.md`.**
>
> Still needed from the shopping list below: GX16-5 pair, fuse holders +
> fuses, barrier strip, cap-multiplier parts (TIP31C/TIP32C, 100Ω R4/R5,
> 10µF/50V C4/C6, 2× 100nF C5/C7, heatsinks, insulators), optional CMC +
> Y1 caps, perfboard/wiring/hardware.
>
> No longer needed: L1/L2/L3 inductors, C1a/C2a/C3a bulk electrolytics,
> 10µF MLCCs (C1c/C2b/C3b), 3 of the 5 100nF, bleed resistors.

## Quick Reference (per rail)

```
+5V:   F1(2A) -> L1(47uH) -> C1a(470uF) -> C1b(100n) -> C1c(10u) -> Rbleed(1k)
+15V:  F2(500mA) -> L2(100uH) -> C2a(220uF) -> C2b(100n+10u) -> R4(100) -> Q1(TIP31C) + C4(10uF) + C5(100nF) -> Rbleed(2.2k)
-15V:  F3(500mA) -> L3(100uH) -> C3a(220uF) -> C3b(100n+10u) -> R5(100) -> Q2(TIP32C) + C6(10uF) + C7(100nF) -> Rbleed(2.2k)

All grounds -> STAR GROUND point -> chassis earth bolt
CMC (3.3mH x2 + 2x 2.2nF Y1) optional front-end
```

## AliExpress Shopping List

| Qty | Part | Search Term | Notes |
|-----|------|------------|-------|
| 1 | GX16-5 connector pair | `GX16-5 aviation connector male female` | Chassis female + cable male |
| 3 | Fuse holder | `5x20 fuse holder PCB mount` | Get 5-pack |
| 2 | 2A fuse | `2A slow blow fuse 5x20` | F1 (+5V) + spares |
| 4 | 500mA fuse | `500mA slow blow fuse 5x20` | F2, F3 + spares |
| 1 | Barrier strip | `5 position barrier strip 15A` | Output distribution |
| 1 | L1 inductor | `47uH 3A shielded inductor` | +5V rail |
| 2 | L2/L3 inductor | `100uH 1.5A shielded inductor` | +/-15V rails |
| 1 | C1a capacitor | `470uF 25V low ESR electrolytic` | Panasonic FM or Nichicon PW |
| 2 | C2a/C3a capacitor | `220uF 35V low ESR electrolytic` | Panasonic FM or Nichicon PW |
| 5 | 100nF ceramic | `100nF 50V ceramic capacitor X7R` | C1b, C2b, C3b, C5, C7 |
| 3 | 10uF MLCC | `10uF 25V MLCC capacitor X7R` | C1c, C2b, C3b |
| 2 | 10uF electrolytic | `10uF 50V electrolytic capacitor` | C4, C6 (base filter) |
| 1 | TIP31C | `TIP31C transistor TO-220` | Q1 (+15V cap mult) |
| 1 | TIP32C | `TIP32C transistor TO-220` | Q2 (-15V cap mult) |
| 5 | 100 ohm resistor | `100 ohm 1/4W metal film resistor` | R4, R5 + spares |
| 5 | 1k resistor | `1k ohm 1/2W metal film resistor` | Rbleed +5V + spares |
| 5 | 2.2k resistor | `2.2k ohm 1/4W metal film resistor` | Rbleed +/-15V + spares |
| 2 | TO-220 heatsink | `TO-220 heatsink clip` | 20C/W |
| 2 | TO-220 insulator | `TO-220 mica insulator kit` | Pad + plastic bush |
| 1 | Perfboard | `perfboard 50x70mm` | 2.54mm pitch |
| 1 | CMC | `common mode choke 3.3mH 2A` | Bourns SRF0905 (optional) |
| 2 | Y1 capacitor | `2.2nF Y1 capacitor 250VAC` | (optional, with CMC) |
| - | Solid wire | `22 AWG solid core wire` | Perfboard traces |
| - | Stranded wire | `18 AWG stranded wire assorted colors` | Red/yel/blu/blk/grn |
| - | Heat shrink | `heat shrink tubing kit` | Assorted |
| - | Ferrules | `wire ferrules kit` | Barrier strip |
| - | Hardware | `M4 bolt nut ring terminal` | Star ground, hardware store |

## Estimated Cost

| Category | Cost |
|----------|------|
| Connectors + fusing | ~$8 |
| Passives (L, C, R) | ~$6 |
| Semiconductors (Q1, Q2) | ~$2 |
| Perfboard + wiring | ~$3 |
| CMC (optional) | ~$2 |
| **Total** | **~$19-21** |
