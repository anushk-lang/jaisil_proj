/**
 * Application Showcase Configuration
 * Defines zones, principles, trends, and content for each application page
 */

export const applicationShowcaseConfig = {
  healthcare: {
    slug: 'healthcare',
    kicker: 'Healthcare Environments',
    quickSpecChips: ['Circadian Lighting', 'Tunable White', 'CRI 90+', 'UGR <19'],
    hero: {
      title: 'Healthcare',
      tagline: 'Lighting that supports healing, comfort, and care excellence',
      imageUrl: 'https://images.unsplash.com/photo-1518031571452-5f37a6d8fb62?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2NDJ8MHwxfHNlYXJjaHwxfHxtb2Rlcm4lMjBoZWFsdGhjYXJlJTIwaW50ZXJpb3IlMjB3YWl0aW5nJTIwYXJlYSUyMG5hdHVyYWwlMjBsaWdodCUyMGFyY2hpdGVjdHVyYWwlMjBsaWdodGluZ3xlbnwwfHx8dGVhbHwxNzczMzU0NzIyfDA&ixlib=rb-4.1.0&q=85',
      imageAlt: 'Modern healthcare interior with natural lighting and architectural design'
    },
    principles: [
      {
        id: 'human-centric',
        title: 'Human-Centric Lighting',
        icon: 'Sun',
        description: 'Circadian-aligned lighting schedules support patient recovery and staff wellbeing. Tunable white technology adjusts color temperature throughout the day to match natural biological rhythms.',
        standards: ['CIE S 026/E:2018', 'CRI >90']
      },
      {
        id: 'layered-approach',
        title: 'Layered Lighting Strategy',
        icon: 'Layers',
        description: 'Combining ambient, task, and accent lighting creates functional flexibility while maintaining visual comfort. Independent control allows staff to adjust lighting for different procedures and times of day.',
        standards: ['EN 12464-1', 'LEED v4']
      },
      {
        id: 'visual-comfort',
        title: 'Visual Comfort & Safety',
        icon: 'Eye',
        description: 'Low glare (UGR <19) and high color rendering ensure patient comfort during rest and accurate color perception for clinical procedures. Proper vertical illuminance aids orientation and wayfinding.',
        standards: ['UGR <19', 'Lux 300-500']
      }
    ],
    zones: [
      {
        id: 'patient-rooms',
        title: 'Patient Rooms',
        intent: 'Support rest, recovery, and gentle orientation with adaptive lighting',
        requirements: [
          'Warm evening scenes (2700K) for sleep support',
          'Night finding mode with low-level guidance (2-5 lux)',
          'Reading task lighting (500 lux) with minimal glare',
          'Staff-friendly controls with scene presets'
        ],
        specs: [
          { label: 'Ambient Illuminance', value: '100-300 lux' },
          { label: 'Task Illuminance', value: '500 lux (reading)' },
          { label: 'CCT Range', value: '2700K–5000K tunable' },
          { label: 'CRI', value: '>90 Ra' },
          { label: 'UGR', value: '<19 (patient viewing angle)' },
          { label: 'Controls', value: 'Scene presets + occupancy sensor' }
        ],
        categorySlugs: ['down-light'],
        maxProducts: 4
      },
      {
        id: 'surgical-suites',
        title: 'Surgical Suites & Procedure Rooms',
        intent: 'Deliver precise illumination for critical procedures with excellent color rendering',
        requirements: [
          'High illuminance for examination areas (1000-1500 lux)',
          'Exceptional color rendering (CRI >95) for tissue assessment',
          'Shadow-free ambient lighting with multiple sources',
          'Dimming capability for pre/post-procedure phases'
        ],
        specs: [
          { label: 'General Lighting', value: '500-1000 lux' },
          { label: 'Examination Areas', value: '1000-1500 lux' },
          { label: 'CCT', value: '4000K-5000K (neutral-cool white)' },
          { label: 'CRI', value: '>95 Ra (R9 >50)' },
          { label: 'UGR', value: '<19' },
          { label: 'Controls', value: 'Dimming 1-100% + emergency override' }
        ],
        categorySlugs: ['down-light', 'panel'],
        maxProducts: 4
      },
      {
        id: 'waiting-corridors',
        title: 'Waiting Areas & Corridors',
        intent: 'Create calming ambiance while ensuring safe navigation and wayfinding',
        requirements: [
          'Adequate general illumination (200-300 lux)',
          'Glare-free indirect lighting to reduce anxiety',
          'Clear wayfinding with vertical illuminance',
          'Energy-efficient controls (daylight harvesting + occupancy)'
        ],
        specs: [
          { label: 'Horizontal Illuminance', value: '200-300 lux' },
          { label: 'Vertical Illuminance', value: '100 lux (wayfinding)' },
          { label: 'CCT', value: '3000K-4000K (warm-neutral)' },
          { label: 'CRI', value: '>80 Ra' },
          { label: 'UGR', value: '<22' },
          { label: 'Controls', value: 'Daylight + occupancy sensors' }
        ],
        categorySlugs: ['linear', 'panel', 'downlights'],
        maxProducts: 8
      }
    ],
    trends: [
      {
        id: 'tunable-white',
        title: 'Tunable White Schedules',
        icon: 'Clock',
        description: 'Preset daypart programs automatically adjust CCT from energizing cool tones (morning) to relaxing warm tones (evening), supporting natural circadian rhythms for patients and staff.'
      },
      {
        id: 'low-glare-optics',
        title: 'Advanced Low-Glare Optics',
        icon: 'Shield',
        description: 'Microprismatic diffusers and indirect lighting strategies minimize discomfort glare (UGR <19) while maintaining required illuminance levels for clinical tasks.'
      },
      {
        id: 'smart-controls',
        title: 'Integrated Control Systems',
        icon: 'Smartphone',
        description: 'DALI-2 and Bluetooth mesh networks enable zone-based scene control, occupancy sensing, and daylight harvesting for energy savings up to 40%.'
      },
      {
        id: 'hygiene-design',
        title: 'Cleanable Surfaces',
        icon: 'Droplet',
        description: 'IP65/IP66 rated fixtures with smooth, non-porous surfaces support rigorous cleaning protocols and infection control standards.'
      }
    ],
    resources: [
      {
        title: 'Specification Checklist',
        items: [
          'Verify CRI >90 for patient rooms and >95 for clinical areas',
          'Confirm UGR <19 for all patient-facing fixtures',
          'Specify tunable white (2700K-5000K) for circadian support',
          'Include occupancy sensors and daylight harvesting controls',
          'Ensure IP65+ rating for areas requiring frequent cleaning'
        ]
      },
      {
        title: 'Standards & Guidelines',
        items: [
          'EN 12464-1: Lighting of indoor work places',
          'CIE S 026/E:2018: CIE System for Metrology of Optical Radiation',
          'DIN 5035-3: Artificial lighting in healthcare buildings',
          'WELL Building Standard v2: Light concept'
        ]
      }
    ],
    faqs: [
      {
        question: 'Why is CRI >90 critical in healthcare settings?',
        answer: 'High Color Rendering Index (CRI >90) ensures accurate color perception, which is essential for clinical assessments, medication identification, and monitoring patient skin tone and condition. In surgical suites, CRI >95 with high R9 (red rendering) is recommended for accurate tissue assessment.'
      },
      {
        question: 'How does circadian lighting benefit patients and staff?',
        answer: 'Circadian-aligned lighting (tunable white 2700K-5000K) supports natural biological rhythms. Cool tones (4000K-5000K) in the morning promote alertness and reduce staff fatigue, while warm tones (2700K-3000K) in the evening support patient rest and sleep quality, potentially reducing recovery times.'
      },
      {
        question: 'What control strategies are most effective in healthcare?',
        answer: 'A combination of scene presets, occupancy sensing, and daylight harvesting provides optimal results. Scene presets allow quick adjustment for different tasks (examination, rest, cleaning), while sensors ensure lights are only on when needed, reducing energy costs by 30-40%.'
      }
    ]
  },
  
  office: {
    slug: 'office',
    kicker: 'Office & Workplace',
    quickSpecChips: ['Glare-Free', 'Tunable White', 'UGR <19', 'DALI Control'],
    hero: {
      title: 'Office',
      tagline: 'Lighting that enhances productivity, wellbeing, and workplace satisfaction',
      imageUrl: 'https://images.unsplash.com/photo-1604610728890-6f4b631ed081?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjAzMzV8MHwxfHNlYXJjaHwxfHxtb2Rlcm4lMjBvZmZpY2UlMjBpbnRlcmlvciUyMHBlbmRhbnQlMjBsaWdodGluZyUyMHdhcm18ZW58MHx8fG9yYW5nZXwxNzczMzU0NzI4fDA&ixlib=rb-4.1.0&q=85',
      imageAlt: 'Modern office interior with warm pendant lighting'
    },
    principles: [
      {
        id: 'productivity-focus',
        title: 'Productivity & Focus',
        icon: 'Target',
        description: 'Proper task illumination (500 lux on desk surfaces) with minimal glare (UGR <19) reduces eye strain and supports concentration during extended screen work. Tunable white technology can boost alertness during peak work hours.',
        standards: ['EN 12464-1', 'UGR <19']
      },
      {
        id: 'visual-ergonomics',
        title: 'Visual Ergonomics',
        icon: 'Monitor',
        description: 'Balanced ambient and task lighting prevents harsh contrast between bright screens and dark surroundings. Indirect lighting components reduce reflections on displays and glossy surfaces.',
        standards: ['ISO 9241-6', 'CIBSE LG7']
      },
      {
        id: 'flexible-spaces',
        title: 'Flexible Space Support',
        icon: 'Grid',
        description: 'Modern offices require adaptable lighting for multiple activities: focused individual work, collaborative meetings, presentations, and breakout spaces. Zoned control allows customization per area.',
        standards: ['WELL Building Standard', 'LEED v4']
      }
    ],
    zones: [
      {
        id: 'open-workstations',
        title: 'Open Plan Workstations',
        intent: 'Deliver uniform, glare-free illumination for computer-based tasks',
        requirements: [
          'Horizontal illuminance 500 lux on desk surfaces',
          'UGR <19 at all seating positions',
          'Minimal screen reflections with indirect/semi-indirect distribution',
          'Individual dimming or local task lighting options'
        ],
        specs: [
          { label: 'Maintained Illuminance', value: '500 lux (desk surface)' },
          { label: 'Uniformity', value: '≥0.7 (Emin/Eavg)' },
          { label: 'CCT', value: '4000K (neutral white)' },
          { label: 'CRI', value: '>80 Ra' },
          { label: 'UGR', value: '<19' },
          { label: 'Controls', value: 'Daylight dimming + occupancy' }
        ],
        categorySlugs: ['panel', 'linear', 'down-light'],
        maxProducts: 8
      },
      {
        id: 'meeting-rooms',
        title: 'Meeting & Conference Rooms',
        intent: 'Support collaboration with adjustable lighting for presentations and video calls',
        requirements: [
          'Dimmable lighting (10-100%) for presentation modes',
          'Adequate vertical illuminance for video conferencing (300 lux on faces)',
          'Accent lighting for feature walls or whiteboards',
          'Scene presets: Meeting / Presentation / Video Call'
        ],
        specs: [
          { label: 'Horizontal Illuminance', value: '300-500 lux' },
          { label: 'Vertical Illuminance', value: '300 lux (face level)' },
          { label: 'CCT', value: '3000K-4000K adjustable' },
          { label: 'CRI', value: '>80 Ra' },
          { label: 'UGR', value: '<19' },
          { label: 'Controls', value: 'Scene control + dimming (DALI/DMX)' }
        ],
        categorySlugs: ['down-light', 'linear', 'panel'],
        maxProducts: 8
      },
      {
        id: 'breakout-reception',
        title: 'Breakout & Reception Areas',
        intent: 'Create inviting, comfortable spaces with architectural lighting character',
        requirements: [
          'Warm color temperatures (3000K) for relaxed atmosphere',
          'Layered lighting: ambient + accent + decorative',
          'Feature lighting for artwork, plants, or architectural details',
          'Energy-efficient controls with time-of-day scheduling'
        ],
        specs: [
          { label: 'Ambient Illuminance', value: '200-300 lux' },
          { label: 'Accent Illuminance', value: '500-750 lux (featured elements)' },
          { label: 'CCT', value: '2700K-3000K (warm white)' },
          { label: 'CRI', value: '>80 Ra' },
          { label: 'UGR', value: '<22' },
          { label: 'Controls', value: 'Scene control + time scheduling' }
        ],
        categorySlugs: ['pendant', 'linear', 'wall'],
        maxProducts: 8
      }
    ],
    trends: [
      {
        id: 'biodynamic-lighting',
        title: 'Biodynamic Lighting Programs',
        icon: 'Sunrise',
        description: 'Automated CCT and intensity changes throughout the workday mimic natural daylight patterns, supporting alertness in mornings and reducing eye strain in afternoons.'
      },
      {
        id: 'wireless-control',
        title: 'Wireless Control Networks',
        icon: 'Wifi',
        description: 'Bluetooth mesh and Zigbee enable easy reconfiguration as office layouts change, with user control via smartphone apps for personalized comfort.'
      },
      {
        id: 'sustainability',
        title: 'Net-Zero Lighting Strategies',
        icon: 'Leaf',
        description: 'High-efficacy LEDs (>130 lm/W) combined with daylight harvesting and occupancy sensing reduce lighting energy by 60-75% compared to traditional systems, supporting LEED and WELL certifications.'
      },
      {
        id: 'acoustic-integration',
        title: 'Lighting + Acoustic Integration',
        icon: 'Volume2',
        description: 'Pendant systems combining sound absorption panels with LED lighting address two critical open-office challenges in one elegant architectural solution.'
      }
    ],
    resources: [
      {
        title: 'Specification Checklist',
        items: [
          'Specify UGR <19 for all computer workstation areas',
          'Include indirect or semi-indirect distribution to minimize screen glare',
          'Verify 500 lux maintained illuminance on task surfaces',
          'Require daylight sensors in perimeter zones (up to 5m from windows)',
          'Include occupancy sensors with 15-minute timeout for open areas'
        ]
      },
      {
        title: 'Standards & Guidelines',
        items: [
          'EN 12464-1: Lighting of indoor work places (office areas)',
          'ISO 9241-6: Ergonomic requirements for VDT work',
          'CIBSE LG7: Lighting for offices',
          'WELL Building Standard v2: Light concept (L01-L08)'
        ]
      }
    ],
    faqs: [
      {
        question: 'Why is UGR <19 critical for office lighting?',
        answer: 'Unified Glare Rating (UGR) <19 prevents discomfort glare that causes eye strain, headaches, and reduced productivity. This is especially important in offices with extensive computer use, where glare from luminaires can reflect on screens or create harsh contrasts.'
      },
      {
        question: 'How does tunable white lighting improve workplace performance?',
        answer: 'Tunable white allows CCT adjustment from 2700K-6500K. Cool tones (5000K-6500K) in morning hours boost alertness and cognitive performance, while warmer tones (3000K-4000K) in afternoon reduce visual fatigue. Studies show 10-25% productivity gains with optimized circadian lighting.'
      },
      {
        question: 'What energy savings can be expected from modern controls?',
        answer: 'A combination of daylight harvesting (20-40% savings in perimeter zones), occupancy sensing (15-30% savings), and task/ambient tuning can reduce lighting energy by 60-75% compared to legacy fluorescent systems without controls. ROI is typically under 3 years.'
      }
    ]
  },

  retail: {
    slug: 'retail',
    kicker: 'Retail Spaces',
    quickSpecChips: ['High CRI', 'Accent Lighting', 'Track Systems', 'Spotlights'],
    hero: {
      title: 'Retail',
      tagline: 'Lighting that showcases products and creates memorable shopping experiences',
      imageUrl: 'https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=800&q=85',
      imageAlt: 'Modern retail store interior'
    },
    principles: [
      { id: 'visual-merchandising', title: 'Visual Merchandising', icon: 'Eye', description: 'Strategic accent lighting highlights key products and creates focal points that guide customers through the space.', standards: ['CRI >90', 'Adjustable beam angles'] },
      { id: 'color-rendering', title: 'True Color Rendering', icon: 'Sun', description: 'High CRI lighting ensures accurate color representation of merchandise, building customer confidence in purchase decisions.', standards: ['CRI >90 Ra', 'R9 >50'] },
      { id: 'flexible-systems', title: 'Flexible Track Systems', icon: 'Grid', description: 'Adaptable track and spotlight systems allow easy reconfiguration as product displays and seasonal layouts change.', standards: ['Track systems', 'Adjustable heads'] }
    ],
    zones: [
      { id: 'general', title: 'General Store Lighting', intent: 'Create inviting ambient lighting', requirements: ['Uniform illumination 300-500 lux', 'Warm white 3000K for comfortable browsing', 'Energy-efficient LED systems'], specs: [{ label: 'Illuminance', value: '300-500 lux' }, { label: 'CCT', value: '3000K' }, { label: 'CRI', value: '>80' }], categorySlugs: ['panel', 'linear'], maxProducts: 4 },
      { id: 'accent', title: 'Accent & Display', intent: 'Highlight featured products and create visual interest', requirements: ['High contrast 3:1 ambient ratio', 'Adjustable spotlights', 'CRI >90 for true colors'], specs: [{ label: 'Accent Illuminance', value: '1000-2000 lux' }, { label: 'Beam Angle', value: '15°-40° adjustable' }, { label: 'CRI', value: '>90' }], categorySlugs: ['spot-light', 'track-light'], maxProducts: 4 }
    ],
    trends: [
      { id: 'dynamic', title: 'Dynamic Scenes', icon: 'Smartphone', description: 'Smart controls allow different lighting scenes for various times of day or promotional events.' },
      { id: 'sustainability', title: 'Energy Efficiency', icon: 'Leaf', description: 'LED systems reduce energy costs by 60-75% while improving light quality.' }
    ],
    resources: [{ title: 'Retail Lighting Guide', items: ['Specify CRI >90 for apparel and cosmetics', 'Use 3000K for warm, inviting atmosphere', 'Include dimming for scene flexibility'] }],
    faqs: [{ question: 'Why is high CRI important in retail?', answer: 'High CRI (>90) ensures products look their true color, helping customers make confident purchase decisions and reducing returns.' }]
  },

  hospitality: {
    slug: 'hospitality',
    kicker: 'Hospitality & Hotels',
    quickSpecChips: ['Warm Ambiance', 'Dimmable', 'Decorative', 'Energy Efficient'],
    hero: {
      title: 'Hospitality',
      tagline: 'Lighting that creates welcoming atmospheres and memorable guest experiences',
      imageUrl: 'https://images.unsplash.com/photo-1566073771259-6a8506099945?w=800&q=85',
      imageAlt: 'Luxury hotel lobby with elegant lighting'
    },
    principles: [
      { id: 'ambiance', title: 'Warm Ambiance', icon: 'Sun', description: 'Layered lighting with warm color temperatures creates inviting, comfortable spaces that make guests feel at home.', standards: ['2700K-3000K', 'Layered design'] },
      { id: 'control', title: 'Scene Control', icon: 'Smartphone', description: 'Advanced dimming and scene control adapts lighting for different times of day and activities.', standards: ['0-10V dimming', 'Scene presets'] },
      { id: 'aesthetics', title: 'Decorative Aesthetics', icon: 'Eye', description: 'Architectural lighting fixtures serve as design elements, enhancing interior aesthetics and brand identity.', standards: ['Custom finishes', 'Designer fixtures'] }
    ],
    zones: [
      { id: 'lobby', title: 'Lobby & Reception', intent: 'Create striking first impressions', requirements: ['Statement chandeliers or pendants', 'Layered ambient + accent', 'Dimmable for day/night transitions'], specs: [{ label: 'Ambient', value: '200-300 lux' }, { label: 'Accent', value: '500-1000 lux' }, { label: 'CCT', value: '2700K-3000K' }], categorySlugs: ['pendant', 'down-light'], maxProducts: 4 },
      { id: 'guest-rooms', title: 'Guest Rooms', intent: 'Provide comfortable, functional lighting', requirements: ['Bedside reading lights', 'Warm ambient lighting', 'Bathroom task lighting'], specs: [{ label: 'Ambient', value: '100-150 lux' }, { label: 'Task', value: '300-500 lux' }, { label: 'CCT', value: '2700K-3000K' }], categorySlugs: ['down-light', 'wall'], maxProducts: 4 }
    ],
    trends: [
      { id: 'smart-rooms', title: 'Smart Room Controls', icon: 'Smartphone', description: 'Guest-controlled lighting via mobile apps or voice commands enhances the luxury experience.' },
      { id: 'wellness', title: 'Circadian Wellness', icon: 'Sunrise', description: 'Tunable white lighting supports guest wellbeing and improved sleep quality.' }
    ],
    resources: [{ title: 'Hospitality Design Tips', items: ['Use warm 2700K-3000K throughout', 'Layer ambient, task, and accent lighting', 'Include dimming in all guest-facing areas'] }],
    faqs: [{ question: 'What color temperature is best for hotels?', answer: '2700K-3000K warm white creates the most inviting, residential feel that guests expect in hospitality spaces.' }]
  },

  education: {
    slug: 'education',
    kicker: 'Educational Facilities',
    quickSpecChips: ['Flicker-Free', 'Uniform Illumination', 'Energy Efficient', 'Low Glare'],
    hero: {
      title: 'Education',
      tagline: 'Lighting that supports learning, focus, and wellbeing for students and staff',
      imageUrl: 'https://images.unsplash.com/photo-1497633762265-9d179a990aa6?w=800&q=85',
      imageAlt: 'Modern classroom with natural lighting'
    },
    principles: [
      { id: 'visual-comfort', title: 'Visual Comfort', icon: 'Eye', description: 'Flicker-free, glare-controlled lighting reduces eye strain during extended reading and screen work.', standards: ['UGR <19', 'Flicker-free'] },
      { id: 'uniformity', title: 'Uniform Illumination', icon: 'Grid', description: 'Consistent light levels across work surfaces ensure all students have equal visibility and comfort.', standards: ['500 lux on desks', 'Uniformity ≥0.7'] },
      { id: 'efficiency', title: 'Energy Efficiency', icon: 'Leaf', description: 'LED systems with smart controls reduce operating costs while maintaining ideal learning conditions.', standards: ['>120 lm/W', 'Occupancy sensors'] }
    ],
    zones: [
      { id: 'classrooms', title: 'Classrooms', intent: 'Support focused learning and reading', requirements: ['500 lux on work surfaces', 'UGR <19 for all seating', 'Flicker-free LED', 'Daylight integration'], specs: [{ label: 'Illuminance', value: '500 lux' }, { label: 'CCT', value: '4000K' }, { label: 'CRI', value: '>80' }, { label: 'UGR', value: '<19' }], categorySlugs: ['panel', 'linear'], maxProducts: 4 }
    ],
    trends: [
      { id: 'human-centric', title: 'Circadian Support', icon: 'Sun', description: 'Tunable white lighting aligns with natural rhythms, supporting alertness and wellbeing.' },
      { id: 'smart-controls', title: 'Smart Classroom Controls', icon: 'Smartphone', description: 'Integrated systems adjust lighting for different teaching modes (lecture, presentation, group work).' }
    ],
    resources: [{ title: 'Educational Lighting Standards', items: ['Maintain 500 lux on work surfaces (EN 12464-1)', 'Ensure UGR <19 for all seating positions', 'Use 4000K neutral white for alertness', 'Include daylight sensors near windows'] }],
    faqs: [{ question: 'Why is flicker-free lighting important in schools?', answer: 'Flicker-free lighting prevents eye strain, headaches, and reduced concentration that can occur with poor quality light sources during extended reading and screen work.' }]
  },

  residential: {
    slug: 'residential',
    kicker: 'Residential Spaces',
    quickSpecChips: ['Warm White', 'Dimmable', 'Smart Control', 'Energy Saving'],
    hero: {
      title: 'Residential',
      tagline: 'Lighting that makes your house a home with comfort, style, and efficiency',
      imageUrl: 'https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?w=800&q=85',
      imageAlt: 'Modern residential living room with layered lighting'
    },
    principles: [
      { id: 'warmth', title: 'Warm Ambiance', icon: 'Sun', description: 'Warm white 2700K-3000K lighting creates cozy, residential atmospheres in living spaces.', standards: ['2700K-3000K', 'High CRI >90'] },
      { id: 'layers', title: 'Layered Design', icon: 'Layers', description: 'Combining ambient, task, and accent lighting provides flexibility for different activities and moods.', standards: ['Multiple layers', 'Dimming control'] },
      { id: 'smart-home', title: 'Smart Integration', icon: 'Smartphone', description: 'Voice control and app-based systems offer convenient lighting management and energy savings.', standards: ['Voice compatible', 'App control'] }
    ],
    zones: [
      { id: 'living', title: 'Living Spaces', intent: 'Create comfortable, versatile lighting', requirements: ['Warm 2700K-3000K', 'Layered ambient + accent', 'Dimmable controls', 'Decorative fixtures'], specs: [{ label: 'Ambient', value: '100-200 lux' }, { label: 'Task/Accent', value: '300-500 lux' }, { label: 'CCT', value: '2700K-3000K' }], categorySlugs: ['down-light', 'pendant', 'wall'], maxProducts: 4 }
    ],
    trends: [
      { id: 'voice-control', title: 'Voice Control', icon: 'Smartphone', description: 'Integration with Alexa, Google, Siri for hands-free lighting control.' },
      { id: 'tunable', title: 'Tunable White', icon: 'Sunrise', description: 'Adjust color temperature from warm to cool throughout the day for comfort and energy.' }
    ],
    resources: [{ title: 'Residential Lighting Tips', items: ['Use 2700K-3000K for cozy ambiance', 'Layer ambient, task, and accent lighting', 'Include dimmers in all living spaces', 'Consider smart bulbs for flexibility'] }],
    faqs: [{ question: 'What color temperature is best for homes?', answer: '2700K-3000K warm white creates the most comfortable, residential feel. Use 2700K for living rooms and bedrooms, 3000K for kitchens.' }]
  },

  industrial: {
    slug: 'industrial',
    kicker: 'Industrial & Warehouse',
    quickSpecChips: ['High Bay', 'High Output', 'Durable', 'Motion Sensors'],
    hero: {
      title: 'Industrial',
      tagline: 'Powerful, efficient lighting for manufacturing, warehousing, and industrial operations',
      imageUrl: 'https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?w=800&q=85',
      imageAlt: 'Industrial warehouse with high bay lighting'
    },
    principles: [
      { id: 'high-output', title: 'High Output', icon: 'Sun', description: 'Powerful high-bay fixtures deliver required illumination for large spaces with high ceilings.', standards: ['200-500 lux', 'High mounting (6-15m)'] },
      { id: 'durability', title: 'Rugged Durability', icon: 'Shield', description: 'Industrial-grade fixtures withstand harsh conditions, vibration, dust, and temperature extremes.', standards: ['IP65+', 'IK08+ impact rating'] },
      { id: 'efficiency', title: 'Energy Efficiency', icon: 'Leaf', description: 'LED high-bays with sensors reduce energy costs by 70%+ compared to legacy HID systems.', standards: ['>130 lm/W', 'Motion sensors'] }
    ],
    zones: [
      { id: 'warehouse', title: 'Warehouse & Storage', intent: 'Provide adequate illumination for safe operations', requirements: ['200-300 lux floor level', 'High-bay LED fixtures', 'Occupancy sensors for aisles', 'Emergency backup'], specs: [{ label: 'Illuminance', value: '200-300 lux' }, { label: 'Mounting Height', value: '6-15 meters' }, { label: 'CCT', value: '5000K' }, { label: 'IP Rating', value: 'IP65' }], categorySlugs: ['high-bay', 'linear', 'flood-light'], maxProducts: 4 }
    ],
    trends: [
      { id: 'smart-sensors', title: 'Smart Sensors', icon: 'Smartphone', description: 'Advanced occupancy and daylight sensors reduce energy use by 40-60%.' },
      { id: 'maintenance', title: 'Long Life', icon: 'Clock', description: '100,000+ hour LED lifespan dramatically reduces maintenance costs and downtime.' }
    ],
    resources: [{ title: 'Industrial Lighting Guide', items: ['Specify 200-300 lux for general warehouse areas', 'Use 5000K cool white for alertness', 'Include IP65+ rating for dusty environments', 'Add occupancy sensors for 40%+ energy savings'] }],
    faqs: [{ question: 'What illumination level is needed for warehouses?', answer: '200-300 lux is standard for general warehouse storage areas. Increase to 300-500 lux for detailed work or picking operations.' }]
  },

  outdoor: {
    slug: 'outdoor',
    kicker: 'Outdoor & Landscape',
    quickSpecChips: ['Weatherproof', 'Energy Efficient', 'Smart Controls', 'Long Life'],
    hero: {
      title: 'Outdoor',
      tagline: 'Durable, efficient lighting for streets, pathways, landscapes, and architectural facades',
      imageUrl: 'https://images.unsplash.com/photo-1519501025264-65ba15a82390?w=800&q=85',
      imageAlt: 'Outdoor pathway lighting at dusk'
    },
    principles: [
      { id: 'weatherproof', title: 'All-Weather Durability', icon: 'Shield', description: 'IP66/IP67 rated fixtures withstand rain, snow, UV exposure, and temperature extremes.', standards: ['IP66/IP67', 'IK08+ impact'] },
      { id: 'efficiency', title: 'Energy & Cost Savings', icon: 'Leaf', description: 'LED systems with smart controls reduce municipal and facility lighting costs by 60-80%.', standards: ['>120 lm/W', 'Photocell + timer'] },
      { id: 'safety', title: 'Safety & Security', icon: 'Eye', description: 'Proper illumination improves visibility, wayfinding, and security for pedestrians and vehicles.', standards: ['EN 13201 roads', '10-20 lux pathways'] }
    ],
    zones: [
      { id: 'streets', title: 'Streets & Roadways', intent: 'Ensure safe vehicle and pedestrian traffic', requirements: ['Uniform illumination per EN 13201', 'Cutoff optics to minimize glare', 'Smart controls for adaptive lighting'], specs: [{ label: 'Illuminance', value: '10-30 lux (road class)' }, { label: 'CCT', value: '4000K-5000K' }, { label: 'IP Rating', value: 'IP66' }], categorySlugs: ['street-light', 'flood-light'], maxProducts: 4 },
      { id: 'pathways', title: 'Pathways & Landscapes', intent: 'Provide safe, attractive pathway lighting', requirements: ['10-20 lux path surface', 'Bollard or low-level fixtures', 'Warm white for residential areas'], specs: [{ label: 'Illuminance', value: '10-20 lux' }, { label: 'CCT', value: '3000K-4000K' }, { label: 'IP Rating', value: 'IP65' }], categorySlugs: ['bollard', 'inground', 'wall'], maxProducts: 4 }
    ],
    trends: [
      { id: 'smart-city', title: 'Smart City Integration', icon: 'Smartphone', description: 'Connected street lights with sensors enable remote monitoring, adaptive dimming, and data collection.' },
      { id: 'solar', title: 'Solar Power', icon: 'Sun', description: 'Solar-powered fixtures eliminate wiring costs and enable sustainable off-grid installations.' }
    ],
    resources: [{ title: 'Outdoor Lighting Standards', items: ['Follow EN 13201 for roadway lighting', 'Use IP66+ for exposed locations', 'Specify 4000K-5000K for streets, 3000K for residential pathways', 'Include photocells and timers for automatic control'] }],
    faqs: [{ question: 'What IP rating is needed for outdoor lighting?', answer: 'IP65 minimum for most outdoor applications. Use IP66/IP67 for areas with direct water exposure or high-pressure washing requirements.' }]
  },

  'museum-gallery': {
    slug: 'museum-gallery',
    kicker: 'Museums & Galleries',
    quickSpecChips: ['High CRI', 'Precise Control', 'UV-Free', 'Adjustable Beams'],
    hero: {
      title: 'Museum & Gallery',
      tagline: 'Precision lighting that protects and showcases art, artifacts, and exhibitions',
      imageUrl: 'https://images.unsplash.com/photo-1554907984-15263bfd63bd?w=800&q=85',
      imageAlt: 'Museum gallery with artwork and track lighting'
    },
    principles: [
      { id: 'preservation', title: 'Art Preservation', icon: 'Shield', description: 'UV-free LED lighting prevents fading and degradation of sensitive artwork, textiles, and historical artifacts.', standards: ['UV-free LED', '<10 lux for sensitive items'] },
      { id: 'color-accuracy', title: 'Exceptional Color Rendering', icon: 'Eye', description: 'CRI >95 with high R9 ensures accurate color representation, revealing every detail and nuance of artwork.', standards: ['CRI >95', 'R9 >80', 'TM-30 Rf >90'] },
      { id: 'precision', title: 'Precision Control', icon: 'Target', description: 'Adjustable spotlights with multiple beam angles allow precise highlighting of individual pieces without spill light.', standards: ['Adjustable beams 10°-60°', 'Track systems'] }
    ],
    zones: [
      { id: 'galleries', title: 'Gallery Spaces', intent: 'Showcase artwork with precision and protection', requirements: ['50-300 lux on artwork (material dependent)', 'CRI >95 for color accuracy', 'Adjustable spotlights on track', 'No UV exposure'], specs: [{ label: 'Artwork Illuminance', value: '50-300 lux' }, { label: 'CCT', value: '3000K-4000K' }, { label: 'CRI', value: '>95 (R9 >80)' }, { label: 'Beam Angle', value: '15°-40° adjustable' }], categorySlugs: ['spot-light', 'track-light', 'down-light'], maxProducts: 4 }
    ],
    trends: [
      { id: 'led-precision', title: 'LED Museum Optics', icon: 'Target', description: 'Advanced LED spotlights with precise beam control and exceptional color rendering replace legacy halogen systems.' },
      { id: 'smart-dimming', title: 'Automated Dimming', icon: 'Clock', description: 'Lighting levels automatically adjust to reduce exposure hours, extending artwork lifespan while maintaining visitor experience.' }
    ],
    resources: [{ title: 'Museum Lighting Guide', items: ['Specify CRI >95 with R9 >80 for all artwork', 'Limit to 50 lux for sensitive materials (watercolors, textiles)', 'Use 150-300 lux for oil paintings and sculptures', 'Ensure zero UV output from all sources', 'Include track systems for flexibility'] }],
    faqs: [{ question: 'Why is high CRI critical for museums?', answer: 'CRI >95 with high R9 (red rendering) ensures colors appear as the artist intended. Lower CRI distorts colors, particularly reds and skin tones, diminishing the viewing experience.' }]
  }
};

/**
 * Get showcase config for a specific application
 */
export function getApplicationShowcase(applicationSlug) {
  return applicationShowcaseConfig[applicationSlug] || null;
}

/**
 * Get all available application showcases
 */
export function getAllApplicationShowcases() {
  return Object.keys(applicationShowcaseConfig);
}
