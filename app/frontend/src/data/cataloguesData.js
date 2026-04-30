// Complete catalogues data from lumibright.co.uk
// PDFs are served via backend proxy to avoid CORS issues
const API_URL = process.env.REACT_APP_BACKEND_URL;

export const cataloguesData = {
  catalogues: [
    {
      id: 1,
      title: "Lumibright Pro Indoor Catalogue 2025 | Smart LED Lighting Solutions",
      description: "Discover the Lumibright Pro Indoor Catalogue 2025 – a comprehensive collection of high-performance LED lighting solutions designed for commercial and residential spaces. Explore over 4,000 certified, energy-efficient products with advanced dimming options, sleek designs, and sustainable lighting technology.",
      thumbnail: "/catalogues/thumbnails/lbp.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LUMIBRIGHT-PRO_INDOOR_CATALOGUE_25.pdf`,
      featured: true,
      year: 2025
    },
    {
      id: 2,
      title: "LB Acoustic Lighting Collections",
      description: "Acoustic lighting is an innovative technology that may dramatically reduce ambient noise in open-plan business spaces. It integrates design and function to improve workplace aesthetics and acoustics, resulting in distraction-free, productive, and pleasant settings.",
      thumbnail: "/catalogues/thumbnails/acoustic-p.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LB_acoustics_1_low_.pdf`
    },
    {
      id: 3,
      title: "Lumibright's Modular Lighting System",
      description: "This system enhances versatility, simplifies maintenance, and promotes sustainability, catering to diverse lighting needs and design preferences featuring interchangeable components for customization.",
      thumbnail: "/catalogues/thumbnails/modular-web.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/MODULAR.pdf`
    },
    {
      id: 4,
      title: "LUMIARC Lighting Concept Look Book",
      description: "Introducing the LUMIARC Lighting Concept Look Book! Explore the latest trends in minimalist and colorful finishes, and discover how lighting can transform any space.",
      thumbnail: "/catalogues/thumbnails/lumiarc-catelog.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/lumiarc-lighting-concept-look-book.pdf`
    },
    {
      id: 5,
      title: "LUMIVILLE Landscape Lighting - Catalogue Version 1.0",
      description: "The new LUMIVILLE Outdoor Lighting Catalogue has now arrived and contains a vastly expanded portfolio of ranges. Exterior Light Fixtures are a vital part of your home's overall look and perceived value.",
      thumbnail: "/catalogues/thumbnails/lumiville-landscape.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/lumiville-landscape-lighting-catalogue-version-1.0.pdf`
    },
    {
      id: 6,
      title: "Curved Magneto Modular Lighting System",
      description: "Lumibright's Curved magneto track is a minimalistic track lighting solution that connects and powers its LED heads via a magnetic core.",
      thumbnail: "/catalogues/thumbnails/curved-magneto.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/curved-magento-modular-lighting-system.pdf`
    },
    {
      id: 7,
      title: "LUMIDECO Designer Collections",
      description: "LUMIDECO consists of innovative brand new functional decoratives, designer lighting family, architectural lightings, office lighting products, hospitality lighting segments.",
      thumbnail: "/catalogues/thumbnails/lumideco-designer.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/lumideco-designer-collections.pdf`
    },
    {
      id: 8,
      title: "Magnetic Modular Lighting Systems",
      description: "Magneto has Revolutionized track Systems. No tools are required, as insets are installed using magnets, which gives you the flexibility to combine them in a variety of ways.",
      thumbnail: "/catalogues/thumbnails/magneto-modular.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/Magnetic_Modular_Lighting_System.pdf`
    },
    {
      id: 9,
      title: "Linear is the New Light - ESPADA Collections",
      description: "A complete range of Indoor Lighting solutions inspired to interpret light with passion and cleverness, paying attention to both technological innovation and the emotions that light is able to excite.",
      thumbnail: "/catalogues/thumbnails/espada.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/linear-is-the-new-light-espada-collections.pdf`
    },
    {
      id: 10,
      title: "Seamless LED Ribbon - A COB Flexible Technology Collection",
      description: "The Seamless LED Ribbon collection is modern technology linear chip-on-board LED array fabricated on a flexible printed circuit board.",
      thumbnail: "/catalogues/thumbnails/lumiflex-cob.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/seamless-led-ribbon-a-cob-flexible-technology-collection-2020.pdf`
    },
    {
      id: 11,
      title: "LUMIBRIGHT Indoor Designer Wall Lights Collection",
      description: "A complete range of Indoor Lighting solutions inspired to interpret light with passion and cleverness...",
      thumbnail: "/catalogues/thumbnails/lumiindoor.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/lumibright-indoor-designer-wall-lights-collection.pdf`
    },
    {
      id: 12,
      title: "LUMIBRIGHT Proud to Introduce LUMIVILLE Collection",
      description: "LUMIBRIGHT proud to introduce LUMIVILLE collections...",
      thumbnail: "/catalogues/thumbnails/lumiville.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LUMIBRIGHT-Proud-to-Introduce-LUMIVILLE-Collection.pdf`
    },
    {
      id: 13,
      title: "LUMIDECO Collections",
      description: "Introducing 2018 New collection of LUMIDECO from the decorative range of LUMIBRIGHT.",
      thumbnail: "/catalogues/thumbnails/lumideco-2018.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LUMIDECO-Collections.pdf`
    },
    {
      id: 14,
      title: "LUMIFLEX Catalogue Vol 4.1",
      description: "LUMIFLEX products excel in the ability to integrate into different architectural environments. Flexible in the application from Indoor Cove lighting to Outdoor applications.",
      thumbnail: "/catalogues/thumbnails/lumiflex-vol4.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LUMIFLEX-Catalogue-Vol-4.1.pdf`
    },
    {
      id: 15,
      title: "LUMIRETRO Catalogue Vol 4.1",
      description: "Download LUMIRETRO Catalogue Vol 4.1",
      thumbnail: "/catalogues/thumbnails/lumiretro.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LUMIRETRO-Catalogue-Vol-4.1.pdf`
    },
    {
      id: 16,
      title: "LUMIBRIGHT Outdoor Catalogue Vol 4.1",
      description: "Download LUMIBRIGHT Outdoor Catalogue Vol 4.1",
      thumbnail: "/catalogues/thumbnails/outdoor-vol4.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/lumibright-outdoor-catalogue-vol-4.1.pdf`
    },
    {
      id: 18,
      title: "REFLEXO - Spot Light Collection",
      description: "Reflexo is the incorporate indirect lighting into direct lighting design techniques and minimizes the anti-glare value via optical design.",
      thumbnail: "/catalogues/thumbnails/reflexo.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/REFLEXO-LUMIBRIGHT_1.pdf`
    },
    {
      id: 19,
      title: "Giro Modular Collection - 2020",
      description: "LUMIDECO consists innovative brand new functional decorative, designer lighting family, architectural lightings, office lighting products, hospitality lighting segments.",
      thumbnail: "/catalogues/thumbnails/giro-modular.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/GIRO-MODULAR-COLLECTION-2020.pdf`
    }
  ],
  quickbooks: [
    {
      id: 1,
      title: "Trimless Bendable Aluminum Profile – Seamless Curved Lighting",
      description: "Discover Lumipro's Trimless Bendable Aluminum Profiles—engineered for seamless, edge-free lighting on curved surfaces.",
      thumbnail: "/catalogues/thumbnails/bendable.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/Lumipro_QuickBook_-Trimless_Bendable_Aluminum_Profile.pdf`
    },
    {
      id: 2,
      title: "Lumitronix Quick Book V1.0 | LED Modules & Drivers",
      description: "Explore Lumitronix Quick Book V1.0 for a full range of high-performance LED modules and drivers.",
      thumbnail: "/catalogues/thumbnails/module-drivers.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LUMITRONIX-_QUICK_BOOK_V1.0_MODULES_DRIVERS.pdf`
    },
    {
      id: 3,
      title: "Modular Magneto Series - Quick Book",
      description: "The new modular magneto series quick book for top rated luxury finished, modular lighting with dimmable and automation features.",
      thumbnail: "/catalogues/thumbnails/magneto-quickbook.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/magneto_-_all_in_one_r3_-_lowres.pdf`
    },
    {
      id: 4,
      title: "LUMIBRICK QuickBook",
      description: "QUICKBOOK VOL.1.1",
      thumbnail: "/catalogues/thumbnails/lumibrick.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/lumibrick-quickbook-2020.pdf`
    },
    {
      id: 5,
      title: "LUMIBRIGHT Outdoor QuickBook 4.1",
      description: "A quick selection of some of most popular LUMIBRIGHT Outdoor lighting solutions",
      thumbnail: "/catalogues/thumbnails/outdoor-quickbook.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LUMIBRIGHT-Outdoor-QuickBook-4.1.pdf`
    },
    {
      id: 6,
      title: "LUMIBRIGHT Indoor QuickBook Vol 4-2",
      description: "Introducing LUMIBRIGHT New Indoor QuickBook Vol 4.2",
      thumbnail: "/catalogues/thumbnails/indoor-quickbook.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LUMIBRIGHT-Indoor-QuickBook-Vol-4-2.pdf`
    },
    {
      id: 7,
      title: "LUMIRETRO QuickBook Vol 4.1",
      description: "Introducing New Collections of Retrofit from LUMIBRIGHT",
      thumbnail: "/catalogues/thumbnails/retro-quickbook.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LUMIRETRO-QuickBook-Vol-4.1.pdf`
    },
    {
      id: 8,
      title: "LUMIPRO QuickBook Vol 5.1",
      description: "Download LUMIPRO QuickBook Vol 5.1",
      thumbnail: "/catalogues/thumbnails/lumipro-quickbook.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LUMIPRO-QuickBook-Vol-5.1.pdf`
    },
    {
      id: 9,
      title: "LUMISYS QuickBook Vol 5.1",
      description: "LUMISYS contains different kinds of track lighting accessories. As a finished system, track lighting is known for its understated contemporary style.",
      thumbnail: "/catalogues/thumbnails/lumisys.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/lumisys-quickbook-vol-5.1.pdf`
    },
    {
      id: 10,
      title: "LUMIFLEX QuickBook Vol 5.1",
      description: "LUMIFLEX products excel in the ability to integrate into different architectural environments.",
      thumbnail: "/catalogues/thumbnails/lumiflex-quickbook.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/lumiflex-quickbook-vol-5.1.pdf`
    },
    {
      id: 11,
      title: "LUMITRONIX QuickBook Vol 5.1",
      description: "Your LED driver is the heart and soul of your LED lighting system. That's why it's so important to choose LUMITRONIX LED Drivers.",
      thumbnail: "/catalogues/thumbnails/lumitronix.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LUMITRONIX.pdf`
    }
  ],
  publications: [
    {
      id: 1,
      title: "LUMIBRIGHT Skylight Series – Smart Sunlight Simulation Lighting",
      description: "Transform indoor spaces with Lumibright's Skylight Series—advanced LED lighting that simulates natural sunlight to support wellness, mood, and circadian rhythm.",
      thumbnail: "/catalogues/thumbnails/skylight.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/LB_Sky_Light.pdf`
    },
    {
      id: 2,
      title: "VERONA Series Ceiling Recessed Lights",
      description: "Verona Series luminary masterpiece offers a harmonious blend of sophistication and brilliance. Backed by a 5-year promise of perfection.",
      thumbnail: "/catalogues/thumbnails/verona-series.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/verona_series.pdf`
    },
    {
      id: 3,
      title: "Modular System for Indoor Architectural Lighting",
      description: "Introducing Modular Range Solutions for Indoor Architectural Lighting. Smart component lighting solutions deliver superior quality.",
      thumbnail: "/catalogues/thumbnails/modular-brochure.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/Modular-System-for-Indoor-Architectural-Lighting.pdf`
    },
    {
      id: 4,
      title: "UV LED Disinfection Lamp",
      description: "Air Circulating Germicidal Lamp Anti-Bacteria Anti-Virus Ares Health Series",
      thumbnail: "/catalogues/thumbnails/lumihealth.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/uv-led-disinfection-lamp.pdf`
    },
    {
      id: 5,
      title: "New Grain Series 2015",
      description: "Grain Series is developed for ruling the industry with the most efficient light source and waterproof rated fixture to use in various applications.",
      thumbnail: "/catalogues/thumbnails/grain-series.jpg",
      pdfUrl: `${API_URL}/api/catalogues/pdf/Grain_Series_New_Arrival.pdf`
    }
  ]
};
