# LUMIBRIGHT Product Structure Rebuild Plan

## 13 Sub-Brands with Hero Images

1. **LUMIINDOOR** - Modern indoor architectural lighting
   - Image: `https://images.unsplash.com/photo-1762928289094-197055a5d5c3?q=85`
   - Categories: Track Light, Spot Light, Down Light, Magnetic Light, Panel Light, Pendant Light, Task Light

2. **LUMIOUTDOOR** - Outdoor/garden lighting solutions  
   - Image: `https://images.unsplash.com/photo-1742786756827-aec2791e0f87?q=85`
   - Categories: Inground Light, Bollard Light, Garden Light, Industrial Light, Wall Washer, Underwater Light, Flood Light, Street Light

3. **LUMIPRO** - Modular linear lighting systems (LEDFlex style)
   - Image: `https://images.unsplash.com/photo-1552096924-926d79970d00?q=85`
   - Categories: Flex Profiles, Surface Profiles, Recessed Profiles

4. **LUMIRETRO** - Vintage/nostalgic lighting
   - Image: `https://images.unsplash.com/photo-1694827892696-98df1d73b707?q=85`
   - Categories: Edison Bulbs, Vintage Pendants, Retro Fixtures

5. **LUMIFLEX** - Flexible LED strips (LEDFlex style)
   - Image: `https://images.unsplash.com/photo-1733913106110-3f9832a788a0?q=85`
   - Categories: COB LED Strips, Flex Range, Neon Flex

6. **LUMITRONIX** - Power supplies/drivers (LEDFlex style)
   - Image: `https://images.unsplash.com/photo-1672689956124-18666b4cdae4?q=85`
   - Categories: LED Drivers, Power Supplies, Controllers

7. **LUMIDECO** - Decorative lighting
   - Image: `https://images.unsplash.com/photo-1769018508631-fe4ebf3fba3a?q=85`
   - Categories: Chandeliers, Decorative Pendants, Statement Pieces

8. **LUMIARC** - Architectural facade lighting
   - Image: `https://images.unsplash.com/photo-1758653754125-8bb6ab702e9e?q=85`
   - Categories: Facade Lighting, Wall Washers, Linear Systems

9. **LUMISYS** - Track lighting systems
   - Image: Search for track lighting (fallback to indoor)
   - Categories: Track Systems, Rail Lights, Gallery Lighting

10. **LUMIVILLE** - Luxury villa outdoor lighting
    - Image: `https://images.unsplash.com/photo-1757840595760-1672370b35e5?q=85`
    - Categories: Landscape Lighting, Path Lights, Feature Lights

11. **LUMIBRICK** - Brick-style integrated lighting
    - Image: `https://images.unsplash.com/photo-1697604758898-b6b21266de5e?q=85`
    - Categories: Brick Lights, Wall Integrated, Step Lights

12. **LUMISOLAR** - Solar-powered lighting
    - Image: `https://images.unsplash.com/photo-1766839500277-b6c3a43c14e5?q=85`
    - Categories: Solar Street Lights, Solar Garden Lights, Solar Bollards

13. **LB PRO / LUMIBRIGHT PRO** - Professional indoor solutions
    - Image: `https://images.unsplash.com/photo-1770992161088-7ad66282c9af?q=85`
    - Categories: Professional Track, Architectural Downlights, Commercial Systems

## New URL Structure

```
/products                                    → Landing page (13 brand boxes)
/products/:brand                             → Brand detail + categories
/products/:brand/:category                   → Product listing (filtered)
/products/:brand/:category/:product-slug     → Super detailed product page
```

## DeltaLight-Style Product Detail Components

- Hero image gallery (multiple angles)
- Technical specifications table
- Electricals (Light source, Dimming, Voltage, Power)
- Design (Finishing, IP/IK ratings, Adjustability)
- Light engine (CRI, CCT, Lumens, Efficacy, Beam angle)
- Downloads section (IES/LDT files, Spec sheets, 3D models, DWG)
- Related products
- Dimensions with technical drawings

## LEDFlex-Style Product Detail Components (for LUMIPRO, LUMIFLEX, LUMITRONIX)

- Profile dimensions (width × height)
- Max flex width
- LED pitch options
- Cutting intervals
- Power consumption per meter
- Material specifications (anodised aluminum, finishes)
- Voltage and beam angle
- Custom configuration options
