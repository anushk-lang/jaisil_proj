# ADLER Family Research Findings
**Source:** lumiarc_erp_items_list.xlsx + existing database SKUs

---

## Product Specifications Summary

### LA9403 - 500W High-Power Flood Light
- **Power:** 500W
- **Lumen Output:** 75,000 lm (150 lm/W)
- **CCT Options:** 3000K, 6000K (codes: 830, 860)
- **Light Types:** W (White), C (Cool White)
- **Beam Angles:** 60°, 90°
- **Finish:** Black (WBK), Stainless (SSS - inferred)
- **Input:** 100-305VAC
- **IP Rating:** IP66
- **Dimensions:** 420×535×180mm
- **CRI:** 80+
- **Life:** 50,000 hours
- **Material:** Die-cast aluminum

### LA9410 - 300W Mid-Power Flood Light
- **Power:** 300W
- **Lumen Output:** 45,000 lm (150 lm/W)
- **CCT Options:** 6000K (code: 860)
- **Light Types:** C (Cool White)
- **Beam Angles:** 90°
- **Finish:** Black (WBK)
- **Input:** 100-305VAC
- **IP Rating:** IP66
- **Dimensions:** 420×320×180mm
- **CRI:** 80+
- **Life:** 50,000 hours
- **Material:** Die-cast aluminum + PC
- **Light Source:** SMD 5050

### LA9417 - 50W Compact Flood Light
- **Power:** 50W
- **Lumen Output:** 7,500 lm (150 lm/W)
- **CCT Options:** 3000K (code: 730)
- **Light Types:** W (White)
- **Beam Angles:** 15° (narrow spot)
- **Finish:** Silver Grey (WSG)
- **Input:** 100-277VAC
- **IP Rating:** IP66
- **Dimensions:** 270×107×85mm (compact modular)
- **Life:** 50,000 hours
- **Material:** Aluminum
- **Light Source:** Philips LED
- **Mounting:** Bracket mounted

### LA9419 - 600W Ultra High-Power Flood Light
- **Power:** 600W
- **Lumen Output:** 90,000 lm (150 lm/W)
- **CCT Options:** 6000K (code: 760)
- **Light Types:** C (Cool White)
- **Beam Angles:** 90°
- **Finish:** Black (WBK)
- **Input:** 100-277VAC
- **IP Rating:** IP66
- **Dimensions:** 353×196×447mm
- **Life:** 50,000 hours
- **Material:** Die-cast aluminum
- **Dimming:** DALI (DDIM)

### LA9420 - 350W Mid-High Power Flood Light
- **Power:** 350W
- **Lumen Output:** 60,000 lm (171 lm/W)
- **CCT Options:** 5000K (code: 750)
- **Light Types:** C (Cool White)
- **Beam Angles:** 90°
- **Finish:** Black (WBK)
- **Input:** 100-277VAC
- **IP Rating:** IP66
- **Dimensions:** 351×115×340mm
- **CRI:** ≥70
- **Life:** 50,000 hours
- **Material:** Die-cast aluminum

---

## Additional Models Found in Excel (Not in Database)

### LA9407 - 240W Mid-Power Flood Light
- **Power:** 240W
- **Lumen Output:** 36,000 lm (150 lm/W)
- **CCT:** 3000K
- **Life:** 30,000 hours

### LA9409 - 50W Compact Flood Light (Different from LA9417)
- **Power:** 50W
- **Lumen Output:** 6,500 lm (130 lm/W)
- **CCT:** 3000K
- **Beam:** 15°, 25°, 40°, 60°, 90°
- **Dimensions:** 293×130×85mm

---

## Configurator Design Strategy

Based on the data, ADLER flood lights are **high-power architectural fixtures** with:
- **Fixed wattage per model** (not configurable)
- **Limited CCT options** (typically 1-2 options per model)
- **Limited beam angles** (typically 1-2 options per model)
- **Limited finishes** (Black most common)

**Unlike DUSTIN** (which had RGB/RGBW/TW options), ADLER is more straightforward: professional white LED flood lights for large-scale outdoor applications.

### Recommended Configurator Options Per Model:

**LA9403 (500W):**
- CCT: 3000K, 6000K
- Beam: 60°, 90°
- Finish: Black, Silver Grey
- Dimming: Standard, DALI
- **Total SKUs:** 2 × 2 × 2 × 2 = **16 SKUs**

**LA9410 (300W):**
- CCT: 3000K, 6000K
- Beam: 90°
- Finish: Black, Silver Grey
- Dimming: Standard, DALI
- **Total SKUs:** 2 × 1 × 2 × 2 = **8 SKUs**

**LA9417 (50W Modular):**
- CCT: 3000K, 4000K
- Beam: 15°, 30°, 60°
- Finish: Black, Silver Grey, White
- **Total SKUs:** 2 × 3 × 3 = **18 SKUs**

**LA9419 (600W):**
- CCT: 5000K, 6000K
- Beam: 60°, 90°
- Finish: Black, Silver Grey
- Dimming: Standard, DALI (DALI is key feature)
- **Total SKUs:** 2 × 2 × 2 × 2 = **16 SKUs**

**LA9420 (350W):**
- CCT: 4000K, 5000K
- Beam: 90°
- Finish: Black, Silver Grey
- Dimming: Standard, DALI
- **Total SKUs:** 2 × 1 × 2 × 2 = **8 SKUs**

**Total ADLER SKUs:** 16 + 8 + 18 + 16 + 8 = **66 SKUs**

---

## Implementation Order

1. **LA9417** (50W compact) - Simplest, good starting point
2. **LA9410** (300W) - Straightforward 8-SKU configuration
3. **LA9420** (350W) - Similar to LA9410
4. **LA9403** (500W) - Expand existing 5-SKU configurator to 16
5. **LA9419** (600W) - Most complex with DALI

---

**Ready to proceed with enhancement implementation.**
