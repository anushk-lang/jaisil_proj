/**
 * Application configuration data for the Application Detail page.
 * Each application defines zones with specs, images, and technical details.
 */
export const applicationConfigs = {
  office: {
    name: 'Offices',
    tagline: 'Human-centric lighting for productivity and wellbeing',
    heroImage: '/ai/applications/offices/hero/hero.png',
    description: 'Architectural lighting solutions that enhance focus, support circadian health, and create comfortable work environments for modern Dubai offices.',
    keyBenefits: [
      'Human-centric tunable white systems',
      'Acoustic-integrated luminaires',
      'Low glare, UGR <19 compliance',
      'WELL Building Standard aligned'
    ],
    zones: [
      {
        id: 'workstations',
        title: 'Workstations',
        kicker: 'ZONE 01',
        intent: 'Create optimal visual conditions for focus work',
        story: 'Human-centric tunable white lighting adapts throughout the day-5000K bright neutral for morning alertness, 4000K balanced for midday concentration, 3000K warm for afternoon calm. Acoustic ceiling baffles integrate LED sources, absorbing sound while providing uniform, glare-free illumination.',
        primaryImage: '/ai/applications/offices/workstations/primary.png',
        alternateImage: '/ai/applications/offices/workstations/alternate.png',
        specs: [
          { label: 'Illuminance', value: '300-500 lux at desk plane', variant: 'neutral' },
          { label: 'CCT Range', value: '3000K-5000K tunable', variant: 'warm' },
          { label: 'Glare Control', value: 'UGR <19', variant: 'neutral' },
          { label: 'CRI', value: '90+ (TM-30 Rf 90)', variant: 'neutral' }
        ],
        technicalDetails: [
          { label: 'Uniformity', value: 'Uo >= 0.7 (task area)' },
          { label: 'Flicker', value: 'SVM <0.4, PstLM <1.0%' },
          { label: 'Controls', value: 'DALI-2, 0-10V dim' },
          { label: 'Mounting', value: 'Recessed, suspended, surface' }
        ],
        categorySlug: 'panel',
        benefits: ['Reduced eye strain', 'Enhanced focus', 'Circadian support']
      },
      {
        id: 'meeting-rooms',
        title: 'Meeting Rooms',
        kicker: 'ZONE 02',
        intent: 'Facilitate collaboration with balanced illumination',
        story: 'Linear pendant systems with precision optics deliver uniform light across conference tables while wallwash reveals travertine textures. Dimmable scenes support video calls, presentations, and brainstorming sessions. Low glare ensures comfort during extended meetings.',
        primaryImage: '/ai/applications/offices/meeting-rooms/primary.png',
        specs: [
          { label: 'Illuminance', value: '300-500 lux, dimmable', variant: 'neutral' },
          { label: 'CCT', value: '3500K neutral-warm', variant: 'warm' },
          { label: 'UGR', value: '<19 for displays', variant: 'neutral' }
        ],
        technicalDetails: [
          { label: 'Scene Control', value: 'Presentation, Meeting, Video Call presets' },
          { label: 'Dimming Range', value: '1-100%, smooth fade' },
          { label: 'Integration', value: 'Compatible with AV automation (Crestron, Control4)' }
        ],
        categorySlug: 'linear',
        benefits: ['Video-call optimized', 'Scene flexibility', 'Presentation support']
      },
      {
        id: 'reception',
        title: 'Reception',
        kicker: 'ZONE 03',
        intent: 'Make a powerful first impression',
        story: 'Halo-backlit feature walls create signature brand moments. Concealed cove lighting provides high-uniformity ambient wash without visible sources. Curved reception desks in brushed bronze receive accent grazing that emphasizes form and material quality.',
        primaryImage: '/ai/applications/offices/reception/primary.png',
        specs: [
          { label: 'Feature Lighting', value: 'Backlit panels, halo effect', variant: 'neutral' },
          { label: 'Ambient CCT', value: '3000K warm welcome', variant: 'warm' },
          { label: 'CRI', value: '90+ for brand materials', variant: 'neutral' }
        ],
        technicalDetails: [
          { label: 'Uniformity', value: 'Vertical Ev >= 150 lux for faces' },
          { label: 'Accent Ratio', value: '3:1 to 5:1 for feature emphasis' },
          { label: 'Mounting', value: 'Concealed cove, recessed linear' }
        ],
        categorySlug: 'linear',
        benefits: ['Brand identity', 'Welcoming atmosphere', 'Architectural emphasis']
      },
      {
        id: 'collaborative-lounge',
        title: 'Collaborative Lounge',
        kicker: 'ZONE 04',
        intent: 'Support informal work and creative exchange',
        story: 'Acoustic luminous panels absorb sound while providing soft, diffuse illumination. Grazing light on ribbed wood walls adds texture and depth. Warm 3000K creates a relaxed, approachable environment that encourages spontaneous collaboration.',
        primaryImage: '/ai/applications/offices/collaborative-lounge/primary.png',
        specs: [
          { label: 'Acoustic Integration', value: 'NRC 0.8+ panels', variant: 'control' },
          { label: 'Illuminance', value: '200-300 lux ambient', variant: 'neutral' },
          { label: 'CCT', value: '3000K warm', variant: 'warm' }
        ],
        technicalDetails: [
          { label: 'Acoustic Performance', value: 'NRC 0.8, seamless LED integration' },
          { label: 'Grazing Optics', value: 'Asymmetric linear for wall emphasis' },
          { label: 'Control', value: 'Wireless scene dimming (Bluetooth Mesh, Casambi)' }
        ],
        categorySlug: 'panel',
        benefits: ['Sound absorption', 'Comfortable ambiance', 'Flexible layout']
      }
    ]
  },
  hospitality: {
    name: 'Hospitality',
    tagline: 'Ambient luxury creating memorable guest experiences',
    heroImage: '/ai/applications/hospitality/hero/hero.png',
    description: 'Layered lighting design that creates atmosphere, guides guests, and enhances the luxury experience across all touchpoints.',
    keyBenefits: [
      'Warm layered ambient scenes',
      'High CRI for material richness',
      'Dynamic scene control',
      'Feature lighting for brand identity'
    ],
    zones: [
      {
        id: 'lobby', title: 'Lobby', kicker: 'ZONE 01',
        intent: 'Create a dramatic arrival experience',
        story: 'Double-height atriums demand dramatic lighting gestures. Cove systems provide indirect ambient wash while chandelier-like linear sculptures become focal points. Accent spots emphasize palm-inspired textures and glossy marble, with reflections carefully controlled to maintain refinement.',
        primaryImage: '/ai/applications/hospitality/lobby/primary.png',
        alternateImage: '/ai/applications/hospitality/lobby/detail.png',
        specs: [
          { label: 'Ambient', value: '150-250 lux indirect cove', variant: 'warm' },
          { label: 'CCT', value: '2700K warm luxury', variant: 'warm' },
          { label: 'CRI', value: '90+ for finishes', variant: 'neutral' }
        ],
        technicalDetails: [
          { label: 'Feature Lighting', value: 'Custom linear sculpture, suspended or wall-mounted' },
          { label: 'Accent Ratio', value: '5:1 to 10:1 for drama' },
          { label: 'Control', value: 'Time-based scenes, manual override' }
        ],
        categorySlug: 'linear',
        benefits: ['Dramatic first impression', 'Brand identity', 'Guided circulation']
      },
      {
        id: 'guest-corridor', title: 'Guest Corridor', kicker: 'ZONE 02',
        intent: 'Guide guests with comfort and elegance',
        story: 'Continuous cove lighting provides soft wayfinding without glare. Low-level floor guidance adds safety during night hours. Ceiling and wall illumination balance to create a sense of spaciousness and calm.',
        primaryImage: '/ai/applications/hospitality/guest-corridor/primary.png',
        specs: [
          { label: 'Illuminance', value: '50-100 lux ambient', variant: 'warm' },
          { label: 'CCT', value: '2700K warm', variant: 'warm' },
          { label: 'Guidance', value: 'Floor-level amber LED', variant: 'warm' }
        ],
        technicalDetails: [
          { label: 'Uniformity', value: 'Uo >= 0.6 horizontal' },
          { label: 'Emergency', value: 'Integrated emergency module available' },
          { label: 'Mounting', value: 'Concealed cove, floor recessed' }
        ],
        categorySlug: 'linear',
        benefits: ['Safe wayfinding', 'Calm atmosphere', 'Energy efficient']
      },
      {
        id: 'restaurant', title: 'Restaurant', kicker: 'ZONE 03',
        intent: 'Enhance dining with layered intimacy',
        story: 'Warm pendants over tables create intimate pools of light. Soft indirect ceiling glow balances ambient illumination. Accent spots in art niches add visual interest and depth. All at 2700K to enhance food presentation and create warmth.',
        primaryImage: '/ai/applications/hospitality/restaurant/primary.png',
        specs: [
          { label: 'Table Lighting', value: '150-200 lux at table', variant: 'warm' },
          { label: 'CCT', value: '2700K warm dim', variant: 'warm' },
          { label: 'CRI', value: '95+ for food color accuracy', variant: 'neutral' }
        ],
        technicalDetails: [
          { label: 'Dimming', value: 'Warm-dim technology (2700K->2200K)' },
          { label: 'Accent Layers', value: 'Track system for art and feature walls' },
          { label: 'Control', value: 'Scene presets: lunch, dinner, late night' }
        ],
        categorySlug: 'pendant',
        benefits: ['Intimate dining mood', 'Food presentation', 'Flexible ambiance']
      },
      {
        id: 'spa', title: 'Spa', kicker: 'ZONE 04',
        intent: 'Support deep relaxation and healing',
        story: 'Indirect cove lighting creates gentle gradients of illumination with no visible sources. Very warm 2700K and low illuminance levels promote parasympathetic response. Light behaves like natural twilight-soft, enveloping, and restorative.',
        primaryImage: '/ai/applications/hospitality/spa/primary.png',
        specs: [
          { label: 'Illuminance', value: '30-80 lux indirect', variant: 'warm' },
          { label: 'CCT', value: '2700K or warmer', variant: 'warm' },
          { label: 'Source Concealment', value: 'Fully hidden, no glare', variant: 'neutral' }
        ],
        technicalDetails: [
          { label: 'Uniformity', value: 'Soft gradients, Uo 0.4-0.6' },
          { label: 'Dimming', value: '1-100%, ultra-smooth fade' },
          { label: 'Color Tuning', value: 'Optional amber/warm-dim (2700K->2200K)' }
        ],
        categorySlug: 'linear',
        benefits: ['Deep relaxation', 'No glare', 'Healing environment']
      }
    ]
  },
  retail: {
    name: 'Retail',
    tagline: 'Illuminate products and create compelling shopping experiences',
    heroImage: '/ai/applications/retail/hero/hero.png',
    description: 'High-CRI accent lighting, uniform ambient illumination, and dynamic control systems that showcase products beautifully and drive sales.',
    keyBenefits: ['CRI 95+ for true color', 'Adjustable accent spotlights', 'Energy-efficient LED track systems', 'Flexible layout adaptation'],
    zones: [
      { id: 'feature-display', title: 'Feature Display', kicker: 'ZONE 01', intent: 'Draw attention to hero products', story: 'Wall-integrated linear systems combined with adjustable accent spots deliver high contrast and visual drama. Neutral 3500K maintains color accuracy while high CRI (95+) ensures fabrics, cosmetics, and materials appear true to life.', primaryImage: '/ai/applications/retail/feature-display/primary.png', specs: [{ label: 'Accent Illuminance', value: '800-1200 lux on display', variant: 'neutral' }, { label: 'CCT', value: '3500K neutral', variant: 'neutral' }, { label: 'CRI', value: 'R9 >80, CRI 95+', variant: 'neutral' }], technicalDetails: [{ label: 'Beam Angle', value: '15-36 adjustable spot' }, { label: 'Accent Ratio', value: '5:1 to 10:1 for emphasis' }, { label: 'Track System', value: '3-circuit magnetic or recessed' }], categorySlug: 'track-light', benefits: ['Product emphasis', 'True color rendering', 'Flexible aiming'] },
      { id: 'aisles', title: 'Aisles', kicker: 'ZONE 02', intent: 'Provide comfortable browsing illumination', story: 'Continuous linear ceiling luminaires with UGR-controlled optics ensure uniform vertical illumination on shelving. Customers browse comfortably without glare or harsh shadows. Neutral 4000K balances energy and warmth.', primaryImage: '/ai/applications/retail/aisles/primary.png', specs: [{ label: 'Vertical Illuminance', value: '300-500 lux on shelving', variant: 'neutral' }, { label: 'CCT', value: '4000K neutral', variant: 'neutral' }, { label: 'UGR', value: '<22 for comfort', variant: 'neutral' }], technicalDetails: [{ label: 'Uniformity', value: 'Uo >= 0.6 horizontal and vertical' }, { label: 'Optics', value: 'Asymmetric distribution for shelves' }, { label: 'Installation', value: 'Continuous run, surface or suspended' }], categorySlug: 'linear', benefits: ['Uniform browsing', 'Low glare', 'Shelf visibility'] },
      { id: 'cash-wrap', title: 'Cash Wrap', kicker: 'ZONE 03', intent: 'Create a positive checkout experience', story: 'Soft indirect ceiling wash provides ambient light while accent halo behind the counter adds architectural interest. Warm 3000K and brushed bronze finishes create a premium, welcoming final touchpoint.', primaryImage: '/ai/applications/retail/cash-wrap/primary.png', specs: [{ label: 'Counter Illuminance', value: '300-400 lux', variant: 'neutral' }, { label: 'CCT', value: '3000K warm', variant: 'warm' }, { label: 'Accent Feature', value: 'Halo backlight', variant: 'neutral' }], technicalDetails: [{ label: 'CRI', value: 'R9 >50, CRI 90+' }, { label: 'Mounting', value: 'Concealed indirect + feature backlight' }, { label: 'Control', value: 'Manual dim or automated time-based' }], categorySlug: 'linear', benefits: ['Welcoming atmosphere', 'Brand reinforcement', 'Task support'] },
      { id: 'fitting-rooms', title: 'Fitting Rooms', kicker: 'ZONE 04', intent: 'Support accurate product evaluation', story: 'Vertical mirror lighting designed for skin-tone accuracy and flattering illumination. CRI 95 with strong R9 ensures fabrics and cosmetics appear true to life. Neutral 3500K provides balanced assessment without color cast.', primaryImage: '/ai/applications/retail/fitting-rooms/primary.png', specs: [{ label: 'Vertical Illuminance', value: '300-500 lux at mirror', variant: 'neutral' }, { label: 'CCT', value: '3500K neutral', variant: 'neutral' }, { label: 'CRI', value: 'R9 >90, CRI 95+', variant: 'neutral' }], technicalDetails: [{ label: 'Shadow Control', value: 'Bilateral mirror lighting, soft frontal fill' }, { label: 'Dimming', value: 'Optional scene: try-on vs. selfie mode' }, { label: 'Color Consistency', value: 'Duv <= 0.002 for accuracy' }], categorySlug: 'linear', benefits: ['Color accuracy', 'Flattering light', 'Purchase confidence'] },
      { id: 'window-display', title: 'Window Display', kicker: 'ZONE 05', intent: 'Attract foot traffic after dark', story: 'Accent lighting with grazing optics on textured backdrops creates visual intrigue from the street. Warm 3000K maintains brand warmth while controlled reflections prevent glare on glass. Dimmable for time-of-day adjustment.', primaryImage: '/ai/applications/retail/window-display/primary.png', specs: [{ label: 'Display Illuminance', value: '1000+ lux on product', variant: 'neutral' }, { label: 'CCT', value: '3000K warm', variant: 'warm' }, { label: 'Beam Control', value: 'Narrow spot, adjustable aim', variant: 'neutral' }], technicalDetails: [{ label: 'Accent Ratio', value: '10:1+ for window punch' }, { label: 'Reflection Control', value: 'Optics designed to minimize glass glare' }, { label: 'Automation', value: 'Time-based scenes, daylight harvesting' }], categorySlug: 'spot-light', benefits: ['Foot traffic attraction', 'After-dark presence', 'Product drama'] }
    ]
  },
  education: {
    name: 'Education',
    tagline: 'Illumination designed for learning and concentration',
    heroImage: '/ai/applications/education/hero/hero.png',
    description: 'Flicker-free, uniform lighting systems that reduce eye strain, support focus, and adapt to diverse learning activities.',
    keyBenefits: ['Flicker-free for extended focus', 'CRI 90+ for material accuracy', 'Tunable white for activity support', 'Uniform desk illumination'],
    zones: [
      { id: 'classroom', title: 'Classroom', kicker: 'ZONE 01', intent: 'Support learning with optimal visual conditions', story: 'Human-centric tunable white systems adapt to learning modes-5000K bright for active lessons, 3500K calm for reading and focus. Uniform desk illumination, low glare optics, and flicker-free performance reduce eye strain during extended study.', primaryImage: '/ai/applications/education/classroom/primary.png', alternateImage: '/ai/applications/education/classroom/alternate.png', specs: [{ label: 'Desk Illuminance', value: '300-500 lux', variant: 'neutral' }, { label: 'CCT Range', value: '3500K-5000K tunable', variant: 'neutral' }, { label: 'Flicker', value: 'SVM <0.4, IEEE 1789 compliant', variant: 'control' }], technicalDetails: [{ label: 'Uniformity', value: 'Uo >= 0.7 on desks' }, { label: 'Blackboard Illumination', value: 'Separate asymmetric wash, UGR <19' }, { label: 'Control', value: 'DALI-2, scene presets (active, focus, presentation)' }], categorySlug: 'panel', benefits: ['Reduced eye strain', 'Activity adaptation', 'Focus support'] },
      { id: 'library', title: 'Library', kicker: 'ZONE 02', intent: 'Create comfortable reading environments', story: 'Vertical wallwash lighting on book spines aids browsing. Reading tables receive low-glare pendants for extended study comfort. Warm oak shelving and 3500K neutral-warm CCT create an inviting, scholarly atmosphere.', primaryImage: '/ai/applications/education/library/primary.png', specs: [{ label: 'Reading Table', value: '300-500 lux', variant: 'neutral' }, { label: 'Shelf Wallwash', value: '200-300 lux vertical', variant: 'neutral' }, { label: 'CCT', value: '3500K neutral-warm', variant: 'warm' }], technicalDetails: [{ label: 'CRI', value: 'CRI 90+ for book covers and materials' }, { label: 'Pendant Optics', value: 'Shielded, UGR <19' }, { label: 'Controls', value: 'Daylight harvesting + manual dim' }], categorySlug: 'linear', benefits: ['Extended reading comfort', 'Easy browsing', 'Quiet ambiance'] },
      { id: 'lecture-hall', title: 'Lecture Hall', kicker: 'ZONE 03', intent: 'Balance stage presence and audience comfort', story: 'Indirect cove lighting provides ambient illumination while step lighting ensures safe circulation. Balanced 4000K supports alertness. Audience area softly lit to allow note-taking without competing with presentation screens.', primaryImage: '/ai/applications/education/lecture-hall/primary.png', specs: [{ label: 'Audience', value: '200-300 lux, dimmable', variant: 'neutral' }, { label: 'Stage', value: '500+ lux if presenting', variant: 'neutral' }, { label: 'CCT', value: '4000K neutral', variant: 'neutral' }], technicalDetails: [{ label: 'Scene Control', value: 'Lecture, presentation, A/V mode presets' }, { label: 'Step Lighting', value: 'Low-level LED for safety during events' }, { label: 'Emergency', value: 'Integrated EM backup' }], categorySlug: 'linear', benefits: ['Presentation flexibility', 'Audience comfort', 'Safety'] },
      { id: 'corridor', title: 'Corridor', kicker: 'ZONE 04', intent: 'Provide safe, welcoming circulation', story: 'Continuous linear lighting ensures uniform wayfinding. Accent lighting at doorways aids navigation. Neutral 4000K and low glare create a comfortable transition space.', primaryImage: '/ai/applications/education/corridor/primary.png', specs: [{ label: 'Illuminance', value: '100-200 lux', variant: 'neutral' }, { label: 'CCT', value: '4000K neutral', variant: 'neutral' }, { label: 'UGR', value: '<22', variant: 'neutral' }], technicalDetails: [{ label: 'Uniformity', value: 'Uo >= 0.5 for safety' }, { label: 'Emergency', value: 'Integrated EM module' }, { label: 'Control', value: 'Occupancy sensing, daylight harvesting' }], categorySlug: 'linear', benefits: ['Safe navigation', 'Energy efficient', 'Wayfinding support'] }
    ]
  },
  healthcare: {
    name: 'Healthcare',
    tagline: 'Healing environments through human-centric illumination',
    heroImage: '/ai/applications/healthcare/hero/hero.png',
    description: 'Circadian-supportive lighting that aids patient recovery, supports clinical tasks, and creates calming spaces for staff and visitors.',
    keyBenefits: ['Circadian rhythm support', 'CRI 95+ for clinical accuracy', 'Low glare for patient comfort', 'Tunable white 2200K-5000K'],
    zones: [
      { id: 'patient-room', title: 'Patient Room', kicker: 'ZONE 01', intent: 'Support healing with circadian lighting', story: 'Human-centric lighting systems deliver bright 5000K daytime stimulation to support wakefulness and healing, then transition to very warm 2200K amber guidance lighting at night. Indirect cove provides glare-free ambient wash. Clinical materials and clean design meet infection control standards.', primaryImage: '/ai/applications/healthcare/patient-room/primary.png', alternateImage: '/ai/applications/healthcare/patient-room/night.png', specs: [{ label: 'Daytime', value: '300-500 lux, 5000K cool', variant: 'cool' }, { label: 'Night', value: '5-15 lux, 2200K amber', variant: 'warm' }, { label: 'CRI', value: '95+ for clinical tasks', variant: 'neutral' }], technicalDetails: [{ label: 'Melanopic Response', value: 'EML >=250 lux daytime for circadian activation' }, { label: 'Night Mode', value: 'Amber LED, minimal blue content' }, { label: 'Control', value: 'Automated + manual override, DALI-2' }], categorySlug: 'panel', benefits: ['Faster recovery', 'Sleep quality', 'Staff efficiency'] },
      { id: 'nurse-station', title: 'Nurse Station', kicker: 'ZONE 02', intent: 'Deliver reliable task illumination', story: 'Uniform task lighting with low-glare linear luminaires supports charting, medication prep, and monitoring. Neutral 4000K maintains alertness during shifts. Clean surfaces and IP-rated luminaires meet hygiene protocols.', primaryImage: '/ai/applications/healthcare/nurse-station/primary.png', specs: [{ label: 'Task Illuminance', value: '500-750 lux', variant: 'neutral' }, { label: 'CCT', value: '4000K neutral', variant: 'neutral' }, { label: 'UGR', value: '<19 for computer tasks', variant: 'neutral' }], technicalDetails: [{ label: 'CRI', value: 'CRI 90+ for medication and charting' }, { label: 'Mounting', value: 'Surface or suspended, IP40+' }, { label: 'Emergency', value: 'Integrated EM backup required' }], categorySlug: 'linear', benefits: ['Clinical accuracy', 'Staff alertness', 'Hygienic design'] },
      { id: 'waiting-area', title: 'Waiting Area', kicker: 'ZONE 03', intent: 'Reduce anxiety with calming illumination', story: 'Warm indirect ceiling lighting and accent wallwash create a comfortable, non-clinical environment. Calming 3500K and soft shadows reduce stress for patients and families.', primaryImage: '/ai/applications/healthcare/waiting-area/primary.png', specs: [{ label: 'Illuminance', value: '200-300 lux ambient', variant: 'neutral' }, { label: 'CCT', value: '3500K neutral-warm', variant: 'warm' }, { label: 'Source Concealment', value: 'Indirect, no direct glare', variant: 'neutral' }], technicalDetails: [{ label: 'Uniformity', value: 'Soft, Uo >= 0.6' }, { label: 'Dimming', value: 'Time-based scenes for early/late hours' }, { label: 'Mounting', value: 'Cove, recessed indirect' }], categorySlug: 'linear', benefits: ['Reduced anxiety', 'Comfortable wait', 'Non-clinical feel'] },
      { id: 'corridor', title: 'Corridor', kicker: 'ZONE 04', intent: 'Ensure safe, continuous wayfinding', story: 'Continuous cove lighting with low-glare downlights ensures uniform illumination for safe navigation 24/7. Neutral 4000K supports alertness for staff while remaining comfortable for patients and visitors.', primaryImage: '/ai/applications/healthcare/corridor/primary.png', specs: [{ label: 'Illuminance', value: '100-200 lux', variant: 'neutral' }, { label: 'CCT', value: '4000K neutral', variant: 'neutral' }, { label: 'Uniformity', value: 'Uo >= 0.6 for safety', variant: 'control' }], technicalDetails: [{ label: 'Vertical Illumination', value: 'Min 75 lux for faces, wayfinding' }, { label: 'Emergency', value: 'Integrated EM, code-compliant' }, { label: 'Control', value: 'Occupancy + time-based dim' }], categorySlug: 'linear', benefits: ['24/7 safety', 'Staff wayfinding', 'Patient comfort'] }
    ]
  },
  residential: {
    name: 'Residential',
    tagline: 'Transform living spaces with intelligent illumination',
    heroImage: '/ai/applications/residential/hero/hero.png',
    description: 'Architectural lighting solutions that create ambiance, support daily rhythms, and enhance the beauty of premium interiors.',
    keyBenefits: ['Smart scene control', 'Warm CCT for comfort', 'Dimmable for mood', 'Architectural integration'],
    zones: [
      { id: 'living-room', title: 'Living Room', kicker: 'ZONE 01', intent: 'Create layered ambient luxury', story: 'Concealed cove lighting provides soft architectural glow. Grazing light on textured plaster walls reveals material richness. Very warm 2700K creates a welcoming, relaxing environment. High CRI ensures fabrics and finishes appear vibrant.', primaryImage: '/ai/applications/residential/living-room/primary.png', specs: [{ label: 'Ambient', value: '150-300 lux', variant: 'warm' }, { label: 'CCT', value: '2700K warm', variant: 'warm' }, { label: 'CRI', value: '90+ for interiors', variant: 'neutral' }], technicalDetails: [{ label: 'Cove Lighting', value: 'Concealed linear LED, indirect wash' }, { label: 'Grazing Optics', value: 'Asymmetric for wall texture' }, { label: 'Control', value: 'Smart home integration (KNX, Lutron, Control4)' }], categorySlug: 'linear', benefits: ['Relaxing ambiance', 'Material enhancement', 'Flexible scenes'] },
      { id: 'kitchen', title: 'Kitchen', kicker: 'ZONE 02', intent: 'Balance task precision and ambient warmth', story: 'Under-cabinet task lighting delivers 500 lux for food preparation. Soft ceiling wash provides ambient balance. Neutral 3500K maintains color accuracy for cooking while reflections on stone countertops are controlled.', primaryImage: '/ai/applications/residential/kitchen/primary.png', specs: [{ label: 'Task (Counter)', value: '500 lux', variant: 'neutral' }, { label: 'Ambient', value: '200-300 lux ceiling', variant: 'neutral' }, { label: 'CCT', value: '3500K neutral-warm', variant: 'neutral' }], technicalDetails: [{ label: 'Under-Cabinet', value: 'Linear LED, diffused lens, shadow-free' }, { label: 'CRI', value: 'CRI 90+, R9 >50 for food color' }, { label: 'Dimming', value: 'Separate zones: task + ambient' }], categorySlug: 'linear', benefits: ['Task precision', 'Cooking safety', 'Ambient flexibility'] },
      { id: 'bedroom', title: 'Bedroom', kicker: 'ZONE 03', intent: 'Support rest and relaxation', story: 'Indirect headboard backlighting and soft cove perimeter glow create a serene, hotel-like atmosphere. Very warm 2400K evening scene promotes relaxation and sleep onset. Dimmable to near-zero for complete darkness.', primaryImage: '/ai/applications/residential/bedroom/primary.png', specs: [{ label: 'Ambient', value: '50-150 lux, dimmable to 0', variant: 'warm' }, { label: 'CCT', value: '2400K-2700K warm', variant: 'warm' }, { label: 'Source Concealment', value: 'Fully indirect', variant: 'neutral' }], technicalDetails: [{ label: 'Dimming Curve', value: 'Log curve for low-end smoothness' }, { label: 'Circadian', value: 'Warm CCT, low melanopic content for evening' }, { label: 'Control', value: 'Bedside wireless, smart home integration' }], categorySlug: 'linear', benefits: ['Sleep preparation', 'Relaxing mood', 'Flexible control'] },
      { id: 'bathroom', title: 'Bathroom', kicker: 'ZONE 04', intent: 'Deliver accurate, flattering illumination', story: 'Mirror lighting designed for accurate skin tones and grooming tasks. CRI 95 with neutral 3500K provides true color rendering. Soft ceiling wash balances ambient without creating harsh shadows.', primaryImage: '/ai/applications/residential/bathroom/primary.png', specs: [{ label: 'Mirror', value: '300-500 lux vertical', variant: 'neutral' }, { label: 'CCT', value: '3500K neutral', variant: 'neutral' }, { label: 'CRI', value: 'CRI 95+, R9 >90', variant: 'neutral' }], technicalDetails: [{ label: 'Shadow Control', value: 'Bilateral mirror lighting, frontal fill' }, { label: 'IP Rating', value: 'IP44 for wet zones' }, { label: 'Dimming', value: 'Optional scene: bright task vs. relaxing bath' }], categorySlug: 'linear', benefits: ['Grooming accuracy', 'Flattering light', 'Task support'] },
      { id: 'corridor', title: 'Corridor', kicker: 'ZONE 05', intent: 'Provide safe circulation and art display', story: 'Linear slot lighting and wallwash on art niches create visual interest along circulation paths. Warm 2700K maintains residential warmth. Low glare ensures comfortable passage.', primaryImage: '/ai/applications/residential/corridor/primary.png', specs: [{ label: 'Illuminance', value: '100-150 lux', variant: 'warm' }, { label: 'CCT', value: '2700K warm', variant: 'warm' }, { label: 'Accent on Art', value: '3:1 ratio', variant: 'neutral' }], technicalDetails: [{ label: 'Mounting', value: 'Recessed slot, wall-mounted uplight' }, { label: 'Control', value: 'Motion sensing + manual override' }, { label: 'CRI', value: 'CRI 90+ for artwork' }], categorySlug: 'linear', benefits: ['Safe passage', 'Art enhancement', 'Residential warmth'] }
    ]
  },
  industrial: {
    name: 'Industrial',
    tagline: 'Robust illumination for demanding work environments',
    heroImage: '/ai/applications/industrial/hero/hero.png',
    description: 'High-output, IP-rated lighting systems engineered for safety, productivity, and energy efficiency in industrial settings.',
    keyBenefits: ['High-output efficiency', 'IP65 weather protection', 'Impact resistance', 'Emergency integration'],
    zones: [
      { id: 'warehouse', title: 'Warehouse', kicker: 'ZONE 01', intent: 'Maximize safety and efficiency', story: 'High-bay LED luminaires deliver uniform illumination across large areas. Neutral 5000K supports alertness and accurate picking. Glare control and wide distribution ensure safe operations. Energy-efficient optics reduce operational costs.', primaryImage: '/ai/applications/industrial/warehouse/primary.png', specs: [{ label: 'Illuminance', value: '200-400 lux at floor', variant: 'neutral' }, { label: 'CCT', value: '5000K daylight', variant: 'cool' }, { label: 'IP Rating', value: 'IP54+ for dust/moisture', variant: 'control' }], technicalDetails: [{ label: 'Mounting Height', value: 'Optimized for 6-12m ceilings' }, { label: 'Distribution', value: 'Wide 120 for efficiency' }, { label: 'Control', value: 'Motion sensing, daylight harvesting' }], categorySlug: 'highbay', benefits: ['Safety compliance', 'Energy savings', 'Accurate picking'] },
      { id: 'production-line', title: 'Production Line', kicker: 'ZONE 02', intent: 'Support precision manufacturing', story: 'Linear task lighting delivers high uniformity directly where needed. High 5000K alertness and CRI 80+ support quality control and detailed assembly. Robust construction withstands vibration and temperature variations.', primaryImage: '/ai/applications/industrial/production-line/primary.png', specs: [{ label: 'Task Illuminance', value: '500-750 lux', variant: 'neutral' }, { label: 'CCT', value: '5000K neutral', variant: 'cool' }, { label: 'CRI', value: 'CRI 80+ for parts inspection', variant: 'neutral' }], technicalDetails: [{ label: 'Uniformity', value: 'Uo >= 0.7 for precision work' }, { label: 'IP Rating', value: 'IP65 for washdown areas' }, { label: 'Emergency', value: 'Integrated EM for safety egress' }], categorySlug: 'linear', benefits: ['Quality assurance', 'Productivity', 'Worker safety'] },
      { id: 'quality-control', title: 'Quality Control', kicker: 'ZONE 03', intent: 'Enable accurate defect detection', story: 'High-CRI lighting for inspection stations. Controlled shadows reveal surface defects. Neutral 4000K and high illuminance ensure inspectors can identify issues quickly and accurately.', primaryImage: '/ai/applications/industrial/quality-control/primary.png', specs: [{ label: 'Inspection Illuminance', value: '750-1000 lux', variant: 'neutral' }, { label: 'CCT', value: '4000K neutral', variant: 'neutral' }, { label: 'CRI', value: 'CRI 90+ (TM-30 Rf >=85)', variant: 'neutral' }], technicalDetails: [{ label: 'Shadow Control', value: 'Multi-angle task lighting for defect visibility' }, { label: 'Color Consistency', value: 'Duv <= 0.003' }, { label: 'Mounting', value: 'Adjustable task arms or overhead linear' }], categorySlug: 'linear', benefits: ['Defect detection', 'Color accuracy', 'Inspector comfort'] },
      { id: 'loading-bay', title: 'Loading Bay', kicker: 'ZONE 04', intent: 'Ensure safe material handling', story: 'Robust outdoor-rated luminaires with neutral 5000K deliver crisp visibility for loading and unloading. IP-rated and impact-resistant construction withstands harsh conditions. Emergency integration ensures code compliance.', primaryImage: '/ai/applications/industrial/loading-bay/primary.png', specs: [{ label: 'Illuminance', value: '150-300 lux', variant: 'neutral' }, { label: 'CCT', value: '5000K daylight', variant: 'cool' }, { label: 'IP Rating', value: 'IP65, IK08 impact', variant: 'control' }], technicalDetails: [{ label: 'Operating Temp', value: '-20C to +50C' }, { label: 'Emergency', value: 'Integrated EM module' }, { label: 'Mounting', value: 'Surface, canopy-mount' }], categorySlug: 'highbay', benefits: ['Weather resistance', 'Safety', 'Durability'] },
      { id: 'office', title: 'Office within Industrial', kicker: 'ZONE 05', intent: 'Provide comfortable admin spaces', story: 'Human-centric tunable lighting brings modern office comfort to industrial settings. Acoustic panels with integrated LED reduce noise. Neutral 4000K supports desk tasks while allowing circadian adaptation.', primaryImage: '/ai/applications/industrial/office/primary.png', specs: [{ label: 'Desk Illuminance', value: '300-500 lux', variant: 'neutral' }, { label: 'CCT', value: '4000K tunable', variant: 'neutral' }, { label: 'Acoustic', value: 'NRC 0.8+ panels', variant: 'control' }], technicalDetails: [{ label: 'Uniformity', value: 'Uo >= 0.7' }, { label: 'UGR', value: '<19 for computer work' }, { label: 'Control', value: 'DALI-2, scene presets' }], categorySlug: 'panel', benefits: ['Admin comfort', 'Noise control', 'Focus support'] }
    ]
  },
  outdoor: {
    name: 'Outdoor',
    tagline: 'Landscape illumination creating safe, beautiful spaces',
    heroImage: '/ai/applications/outdoor/hero/hero.png',
    description: 'Weather-resistant lighting systems for facades, pathways, and landscapes that enhance architecture and ensure safety after dark.',
    keyBenefits: ['IP65+ weather protection', 'Precise beam control', 'Energy-efficient LED', 'Low light pollution'],
    zones: [
      { id: 'facade-wall-grazing', title: 'Facade Wall Grazing', kicker: 'ZONE 01', intent: 'Reveal architectural texture and form', story: 'Precision wall-grazing optics illuminate stone and concrete textures. Warm 3000K emphasizes material richness at night. Minimal light spill and dark-sky compliance protect the nocturnal environment while creating signature building identity.', primaryImage: '/ai/applications/outdoor/facade-wall-grazing/primary.png', specs: [{ label: 'Vertical Illuminance', value: '50-150 lux on facade', variant: 'warm' }, { label: 'CCT', value: '3000K warm', variant: 'warm' }, { label: 'IP Rating', value: 'IP65, IK08', variant: 'control' }], technicalDetails: [{ label: 'Beam Angle', value: 'Asymmetric grazing, 10x60' }, { label: 'Light Spill', value: '<5% upward for dark-sky compliance' }, { label: 'Mounting', value: 'Ground-recessed or wall-bracket' }], categorySlug: 'spot-light', benefits: ['Texture emphasis', 'Building identity', 'Low light pollution'] },
      { id: 'pathways', title: 'Pathways', kicker: 'ZONE 02', intent: 'Ensure safe pedestrian navigation', story: 'Low-level bollard lighting provides glare-controlled wayfinding. Warm 2700K creates a welcoming, human-scale environment. Desert plants receive subtle uplighting for visual interest without overwhelming the night sky.', primaryImage: '/ai/applications/outdoor/pathways/primary.png', specs: [{ label: 'Path Illuminance', value: '20-50 lux', variant: 'warm' }, { label: 'CCT', value: '2700K warm', variant: 'warm' }, { label: 'Glare Control', value: 'Shielded sources, UGR <28', variant: 'control' }], technicalDetails: [{ label: 'Bollard Height', value: '600-900mm for human scale' }, { label: 'IP Rating', value: 'IP65' }, { label: 'Control', value: 'Dusk-to-dawn sensor + manual override' }], categorySlug: 'bollard', benefits: ['Pedestrian safety', 'Welcoming', 'Energy efficiency'] },
      { id: 'parking', title: 'Parking', kicker: 'ZONE 03', intent: 'Deliver uniform safety illumination', story: 'High-uniformity area lighting ensures safe vehicle and pedestrian movement. Neutral 4000K supports visibility and security. Minimal glare and robust construction withstand outdoor conditions.', primaryImage: '/ai/applications/outdoor/parking/primary.png', specs: [{ label: 'Illuminance', value: '20-75 lux horizontal', variant: 'neutral' }, { label: 'CCT', value: '4000K neutral', variant: 'neutral' }, { label: 'IP Rating', value: 'IP65, IK10 vandal-resistant', variant: 'control' }], technicalDetails: [{ label: 'Uniformity', value: 'Uo >= 0.4 for security' }, { label: 'Distribution', value: 'Type III or IV for wide coverage' }, { label: 'Control', value: 'Motion + time-based dimming' }], categorySlug: 'area-light', benefits: ['Security', 'Safety', 'Energy management'] },
      { id: 'canopy', title: 'Canopy', kicker: 'ZONE 04', intent: 'Create welcoming drop-off zones', story: 'Concealed linear luminaires integrated into hotel drop-off canopies provide uniform, glare-free illumination. Warm 3000K creates a welcoming first impression. Recessed mounting preserves clean architectural lines.', primaryImage: '/ai/applications/outdoor/canopy/primary.png', specs: [{ label: 'Illuminance', value: '100-200 lux at ground', variant: 'warm' }, { label: 'CCT', value: '3000K warm', variant: 'warm' }, { label: 'IP Rating', value: 'IP65', variant: 'control' }], technicalDetails: [{ label: 'Mounting', value: 'Recessed or surface-mount linear' }, { label: 'Uniformity', value: 'Uo >= 0.6 for safety' }, { label: 'Control', value: 'Dusk sensor + manual control' }], categorySlug: 'linear', benefits: ['Welcoming arrival', 'Safety', 'Architectural integration'] },
      { id: 'public-plaza', title: 'Public Plaza', kicker: 'ZONE 05', intent: 'Layer landscape and architectural lighting', story: 'Layered outdoor lighting creates depth and drama-step lights define edges, tree uplights add vertical interest, soft ambient glow unifies the space. Warm 3000K creates inviting public spaces after dark.', primaryImage: '/ai/applications/outdoor/public-plaza/primary.png', specs: [{ label: 'Ambient', value: '20-50 lux', variant: 'warm' }, { label: 'Accent', value: 'Tree uplights, step lights', variant: 'warm' }, { label: 'CCT', value: '3000K warm', variant: 'warm' }], technicalDetails: [{ label: 'Layer Strategy', value: 'Base ambient + feature accents + safety markers' }, { label: 'IP Rating', value: 'IP67 for ground-recess, IP65 for uplights' }, { label: 'Control', value: 'Time-based scenes, smart city integration' }], categorySlug: 'landscape', benefits: ['Public safety', 'Placemaking', 'Visual hierarchy'] }
    ]
  },
  'museum-gallery': {
    name: 'Museum & Gallery',
    tagline: 'Artwork preservation lighting',
    heroImage: '/ai/applications/museum-gallery/hero/hero.png',
    description: 'Showcase art and artifacts with museum-grade lighting that balances visual impact with conservation requirements.',
    keyBenefits: ['Museum-grade CRI 98+', 'Zero UV/IR emission', 'Precise beam control', 'Conservation-friendly'],
    zones: [
      { id: 'exhibition', title: 'Exhibition Track Lighting Systems', kicker: 'ZONE 01', intent: 'Precision spotlights with narrow beams highlighting artworks', story: 'Track-mounted systems with museum-grade CRI 98+ deliver exceptional color rendering to reveal artwork as artists intended. Precision beam angles (6-60 degrees) and anti-glare optics eliminate reflections on glazed surfaces. Zero UV/IR emission protects valuable collections from degradation while minimal heat generation preserves delicate materials.', primaryImage: '/ai/applications/museum-gallery/exhibition/primary.png', specs: [{ label: 'Illuminance', value: '150-300 lux adjustable', variant: 'neutral' }, { label: 'CRI', value: 'CRI 98+, R9 >90', variant: 'neutral' }, { label: 'Beam Angle', value: '6-60 degree precision', variant: 'neutral' }], technicalDetails: [{ label: 'UV Content', value: 'Zero UV/IR emission for conservation' }, { label: 'Heat Generation', value: 'Minimal heat, <2W per 100lm' }, { label: 'Control', value: 'Individual fixture dimming, scene presets' }, { label: 'Track System', value: '3-circuit magnetic, universal adapter' }], categorySlug: 'track-system', benefits: ['Artwork protection', 'True color rendering', 'Flexible aiming'] },
      { id: 'circulation', title: 'Circulation & Ambient Gallery Lighting', kicker: 'ZONE 02', intent: 'Indirect LED systems creating wayfinding without competing with exhibits', story: 'Indirect linear systems provide soft ambient illumination for gallery circulation while maintaining visual hierarchy. Warm neutral tones (3500K) create comfortable viewing environments. Hidden sources ensure artwork remains the focus while providing adequate wayfinding and safety illumination.', primaryImage: '/ai/applications/museum-gallery/circulation/primary.png', specs: [{ label: 'Ambient', value: '100-200 lux indirect', variant: 'warm' }, { label: 'CCT', value: '3500K neutral-warm', variant: 'warm' }, { label: 'UGR', value: '<22 for comfort', variant: 'neutral' }], technicalDetails: [{ label: 'Uniformity', value: 'Uo >= 0.6 for safe circulation' }, { label: 'Mounting', value: 'Concealed cove, indirect wash' }, { label: 'Control', value: 'Time-based scenes, manual override' }, { label: 'Emergency', value: 'Integrated EM backup module' }], categorySlug: 'linear', benefits: ['Unobtrusive wayfinding', 'Artwork focus', 'Visitor comfort'] }
    ]
  },
  'jewellery-display': {
    name: 'Jewellery & Display',
    tagline: 'Precision LED lighting for luxury retail & showcase displays',
    heroImage: '/applications/jewellery-display/hero.jpg',
    description: 'Specialist LED lighting solutions engineered to enhance the brilliance of jewellery, watches, gemstones, and luxury goods. High CRI (90+) ensures true colour rendering while low-heat, UV-free technology protects precious items. From intimate showcase cabinets to grand retail interiors, every fixture is designed to make your merchandise sparkle.',
    keyBenefits: [
      'High CRI 90-97 for true colour rendering of gemstones & precious metals',
      'Low heat & UV-free technology protects delicate merchandise',
      'Miniature form factors for discreet showcase integration',
      'Wide CCT range: warm 3000K for gold, daylight 6500K for diamonds',
      'Precision beam angles from 10° to 60° for targeted accent lighting'
    ],
    zones: [
      {
        id: 'showcase-cabinet',
        title: 'Showcase & Cabinet Lighting',
        kicker: 'ZONE 01',
        intent: 'Illuminate jewellery inside display cases with maximum brilliance',
        story: 'Ultra-compact LED fixtures integrate seamlessly into glass cabinets and showcase units. CRI 93-97 reveals the true fire and brilliance of diamonds, emeralds, and precious metals. Low heat output (under 3W per fixture) ensures no thermal damage to sensitive pieces. Narrow beam angles (10°-25°) create dramatic spotlighting on individual pieces while maintaining a clean, uncluttered display aesthetic.',
        primaryImage: '/applications/jewellery-display/cabinet.jpg',
        alternateImage: '/applications/jewellery-display/accent.jpg',
        specs: [
          { label: 'Wattage', value: '1-3W per fixture', variant: 'neutral' },
          { label: 'CRI', value: '93-97 for gemstones', variant: 'warm' },
          { label: 'Beam Angle', value: '10°-25° precision', variant: 'neutral' },
          { label: 'CCT', value: '3000K gold / 5000K diamonds', variant: 'warm' }
        ],
        technicalDetails: [
          { label: 'Heat Output', value: 'Under 2W radiated — safe for all items' },
          { label: 'UV/IR', value: 'Zero UV & IR emission' },
          { label: 'IP Rating', value: 'IP20-IP40 for enclosed cabinets' },
          { label: 'Mounting', value: 'Recessed, surface, magnetic clip' }
        ],
        categorySlug: 'spot-light',
        benefits: ['Maximum sparkle', 'Zero merchandise damage', 'Invisible fixture profile']
      },
      {
        id: 'counter-display',
        title: 'Counter & Display Lighting',
        kicker: 'ZONE 02',
        intent: 'Create inviting presentation areas for customer engagement',
        story: 'Linear and multi-head LED systems illuminate countertop display areas where customers examine jewellery up close. Adjustable beam angles and dimmable drivers allow staff to fine-tune lighting for different presentation scenarios — from diamond grading to casual browsing. Pole-mounted spot lights provide directional accent from above or within the counter itself.',
        primaryImage: '/applications/jewellery-display/counter.jpg',
        alternateImage: '/applications/jewellery-display/showcase.jpg',
        specs: [
          { label: 'Wattage', value: '5-30W depending on counter size', variant: 'neutral' },
          { label: 'CRI', value: '90+ for accurate colour assessment', variant: 'warm' },
          { label: 'Beam Angle', value: '24°-45° medium spread', variant: 'neutral' },
          { label: 'Dimming', value: 'DALI / 0-10V scene control', variant: 'control' }
        ],
        technicalDetails: [
          { label: 'Luminous Efficacy', value: '85-100 lm/W energy efficient' },
          { label: 'Lumen Output', value: '500-2500 lm per fixture' },
          { label: 'Lifespan', value: '50,000+ hours maintenance-free' },
          { label: 'Mounting', value: 'Linear track, pole-mount, recessed' }
        ],
        categorySlug: 'down-light',
        benefits: ['Customer engagement', 'Flexible scenes', 'Professional colour rendering']
      },
      {
        id: 'window-accent',
        title: 'Window & Accent Lighting',
        kicker: 'ZONE 03',
        intent: 'Draw customers in with dramatic window displays',
        story: 'High-power track-mounted and recessed spot lights create dramatic accent lighting for storefront windows and feature displays. Narrow beam angles (12°-25°) concentrate light on hero pieces, while adjustable gimbal heads allow precise aiming. RGB+W rotatable options create dynamic colour-changing scenes for seasonal campaigns and brand events.',
        primaryImage: '/applications/jewellery-display/spotlights.jpg',
        specs: [
          { label: 'Wattage', value: '15-50W high output', variant: 'neutral' },
          { label: 'CRI', value: '90+ with R9 >80', variant: 'warm' },
          { label: 'Beam Angle', value: '12°-25° dramatic accent', variant: 'neutral' },
          { label: 'Features', value: 'Adjustable gimbal, zoomable', variant: 'control' }
        ],
        technicalDetails: [
          { label: 'Lumen Output', value: '1200-4000 lm high intensity' },
          { label: 'Colour Options', value: 'White + RGB+W dynamic scenes' },
          { label: 'Track System', value: '3-circuit, magnetic rail compatible' },
          { label: 'Control', value: 'DALI-2, DMX for colour scenes' }
        ],
        categorySlug: 'track-light',
        benefits: ['Storefront attraction', 'Hero piece highlighting', 'Dynamic scene creation']
      },
      {
        id: 'ambient-general',
        title: 'Ambient & General Lighting',
        kicker: 'ZONE 04',
        intent: 'Create a luxurious ambient atmosphere throughout the store',
        story: 'Recessed downlights and linear ceiling systems provide uniform ambient illumination that complements the accent lighting on displays. Warm 3000K tones create an intimate, luxurious atmosphere typical of high-end jewellers. Dimmable systems allow different ambience levels — brighter for daytime, warmer for evening private viewings.',
        primaryImage: '/applications/jewellery-display/ambient.jpg',
        specs: [
          { label: 'Illuminance', value: '200-500 lux general', variant: 'warm' },
          { label: 'CCT', value: '2700-3000K warm luxury', variant: 'warm' },
          { label: 'CRI', value: '90+ store-wide consistency', variant: 'neutral' },
          { label: 'Glare', value: 'UGR <19 for comfort', variant: 'control' }
        ],
        technicalDetails: [
          { label: 'Uniformity', value: 'Uo >= 0.6 for even illumination' },
          { label: 'Power Range', value: '25-50W recessed, 15-30W/m linear' },
          { label: 'Ceiling Types', value: 'Plasterboard, metal tile, open' },
          { label: 'Control', value: 'Scene-based dimming, time schedules' }
        ],
        categorySlug: 'down-light',
        benefits: ['Luxury ambience', 'Visual comfort', 'Evening viewing modes']
      }
    ],
    projects: [
      {
        id: 'malabar-gold',
        name: 'Malabar Gold & Diamonds',
        location: 'Multi-location, Middle East & India',
        image: '/applications/jewellery-display/projects/project-malabar-1.jpg',
        description: 'Complete showcase lighting for one of the largest gold jewellery retailers. Custom warm-white (3000K) LED systems accentuate the deep lustre of 22K gold across hundreds of display cabinets.',
        taggedFamilies: ['GRAIN', 'RAYOS', 'DILKON'],
        categories: ['Showcase LED', 'Recessed Spots', 'Linear Systems'],
        highlight: 'Over 500 showcase cabinets illuminated across multiple branches'
      },
      {
        id: 'cartier',
        name: 'Cartier',
        location: 'Flagship Boutique',
        image: '/applications/jewellery-display/projects/project-cartier.jpg',
        description: 'Precision accent lighting for Cartier\'s high jewellery and watch collections. Ultra-narrow 10° beam angles spotlight individual timepieces, while 97 CRI fixtures reveal the true brilliance of diamonds.',
        taggedFamilies: ['GRAIN', 'TUBE', 'NICE'],
        categories: ['Showcase LED', 'Track Spots', 'Cabinet Lights'],
        highlight: 'CRI 97 for diamond and precious stone displays'
      },
      {
        id: 'chanel',
        name: 'Chanel',
        location: 'Boutique Interior',
        image: '/applications/jewellery-display/projects/project-chanel.jpg',
        description: 'Ambient and accent lighting creating Chanel\'s signature monochrome luxury atmosphere. Concealed linear systems wash walls in warm light while recessed spots highlight jewellery and accessories.',
        taggedFamilies: ['DILKON', 'GORDO', 'REFLEXO'],
        categories: ['Linear Systems', 'Downlights', 'Recessed Spots'],
        highlight: 'Scene-controlled dimming for day/evening ambience transitions'
      },
      {
        id: 'dior',
        name: 'Dior',
        location: 'Luxury Retail Store',
        image: '/applications/jewellery-display/projects/project-dior.jpg',
        description: 'Theatrical lighting design with dynamic accent zones for seasonal haute joaillerie collections. Track-mounted adjustable spots enable rapid reconfiguration for new display layouts.',
        taggedFamilies: ['TUBE', 'RAYOS', 'WISDOM'],
        categories: ['Track Spots', 'Adjustable Spots', 'Display Lights'],
        highlight: 'Fully reconfigurable track system for seasonal rotations'
      },
      {
        id: 'bulgari',
        name: 'Bulgari',
        location: 'Flagship Store',
        image: '/applications/jewellery-display/projects/project-bulgari.jpg',
        description: 'High-end showcase and cabinet illumination for Bulgari\'s coloured gemstone collections. Tunable white LEDs shift between 3000K for gold settings and 5000K for diamond solitaires.',
        taggedFamilies: ['GRAIN', 'NICE', 'REFLEXO'],
        categories: ['Showcase LED', 'Cabinet Lights', 'Recessed Spots'],
        highlight: 'Tunable white 3000K-5000K for different gemstone types'
      },
      {
        id: 'tag-heuer',
        name: 'TAG Heuer',
        location: 'Watch Boutique',
        image: '/applications/jewellery-display/projects/project-tag.jpg',
        description: 'Precision lighting for luxury timepiece displays. Focused narrow-beam LED spots illuminate watch dials and bezels, revealing intricate mechanical details without glare on glass surfaces.',
        taggedFamilies: ['GRAIN', 'TUBE', 'GORDO'],
        categories: ['Showcase LED', 'Track Spots', 'Ambient Downlights'],
        highlight: 'Anti-glare optics eliminate reflections on watch crystals'
      },
      {
        id: 'louis-vuitton',
        name: 'Louis Vuitton',
        location: 'Maison Store',
        image: '/applications/jewellery-display/projects/project-lv.jpg',
        description: 'Architectural lighting for Louis Vuitton\'s signature trunk displays and high jewellery vitrines. A layered approach combines ambient downlighting with targeted showcase illumination.',
        taggedFamilies: ['GORDO', 'DILKON', 'WISDOM'],
        categories: ['Downlights', 'Linear Systems', 'Display Spots'],
        highlight: 'Multi-layer lighting design with DALI scene control'
      },
      {
        id: 'diamond-gallery',
        name: 'Diamond Gallery',
        location: 'Premium Showroom',
        image: '/applications/jewellery-display/projects/project-diamond.jpg',
        description: 'Ultra-high CRI (97) lighting designed specifically for diamond grading and presentation. Cool-white 5000K-6500K sources bring out the fire and scintillation of loose stones and finished pieces.',
        taggedFamilies: ['RAYOS', 'GRAIN', 'NICE'],
        categories: ['Recessed Spots', 'Showcase LED', 'Cabinet Lights'],
        highlight: '6500K daylight-balanced for professional diamond grading'
      },
      {
        id: 'gold-souk',
        name: 'Gold Souk Store',
        location: 'Traditional Jewellery Retail',
        image: '/applications/jewellery-display/projects/project-gold-store.jpg',
        description: 'Warm ambient lighting for traditional gold jewellery retail. 2700-3000K warm-white LEDs enhance the rich yellow tones of gold ornaments, creating an inviting shopping atmosphere.',
        taggedFamilies: ['REFLEXO', 'GORDO', 'DILKON'],
        categories: ['Recessed Spots', 'Downlights', 'Linear Systems'],
        highlight: '2700K extra-warm for maximum gold lustre enhancement'
      }
    ]
  },
  'outdoor-guide': {
    name: 'Outdoor Lighting',
    tagline: 'Architectural outdoor LED solutions for landscape, facade & urban environments',
    heroImage: '/applications/outdoor-guide/hero.jpg',
    description: 'Complete outdoor lighting solutions engineered for durability and performance in all weather conditions. From bollard pathway lighting to high-power facade projectors, every fixture is IP65-IP68 rated with marine-grade finishes. Die-cast aluminium construction, UV-stable coatings, and corrosion-resistant hardware ensure decades of maintenance-free operation.',
    keyBenefits: [
      'IP65-IP68 weatherproof across the entire range',
      'Die-cast aluminium with marine-grade corrosion resistance',
      'Multiple CCT options: 2700K warm to 6500K daylight',
      'Beam angles from 5° ultra-narrow to 120° wide flood',
      'Dark Grey, Sanded Black & Silver finish options',
      'IK08-IK10 impact resistance for public spaces'
    ],
    zones: [
      {
        id: 'facade-projector',
        title: 'Facade & Architectural Projection',
        kicker: 'ZONE 01',
        intent: 'High-power LED projectors for dramatic building facade illumination',
        story: 'The OVIEDO projector series delivers precision facade lighting with beam angles from 5° ultra-narrow spot to 120° wide flood. Die-cast aluminium housings with IP65-IP68 ratings withstand extreme weather while delivering up to 12,000 lumens. DALI-2 and DMX512 control options enable dynamic facade scenes. Available in 15W to 500W power range to suit any building scale.',
        primaryImage: '/applications/outdoor-guide/facade-accent.jpg',
        alternateImage: '/applications/outdoor-guide/projector-zone.jpg',
        specs: [
          { label: 'Power Range', value: '15W – 500W', variant: 'neutral' },
          { label: 'IP Rating', value: 'IP65 – IP68', variant: 'warm' },
          { label: 'Beam Angles', value: '5° to 120°', variant: 'neutral' },
          { label: 'Lumen Output', value: 'Up to 12,000lm', variant: 'warm' }
        ],
        technicalDetails: [
          { label: 'Housing', value: 'Die-cast aluminium, powder coated' },
          { label: 'Optics', value: 'Precision PMMA lens, anti-glare' },
          { label: 'Control', value: 'DALI-2, DMX512, 0-10V' },
          { label: 'Mounting', value: 'Adjustable bracket, pole, ground' }
        ],
        categorySlug: 'projector-light',
        benefits: ['Dramatic building illumination', 'Extreme weather resistance', 'Dynamic scene control']
      },
      {
        id: 'pathway-bollard',
        title: 'Pathway & Bollard Lighting',
        kicker: 'ZONE 02',
        intent: 'Safe pedestrian guidance with architectural bollard designs',
        story: 'A comprehensive range of bollard luminaires from the classic CASTLE and CORNWAL to the contemporary RAMSEY and PURLEY. Heights from 300mm to 1200mm with die-cast aluminium or stainless steel construction. IP65 rated with IK08 impact resistance for public spaces. 360° or directional light distribution options illuminate pathways, parks, and pedestrian zones.',
        primaryImage: '/applications/outdoor-guide/bollard-zone.jpg',
        alternateImage: '/applications/outdoor-guide/pathway-ambient.jpg',
        specs: [
          { label: 'Power Range', value: '3W – 24W', variant: 'neutral' },
          { label: 'IP Rating', value: 'IP65', variant: 'warm' },
          { label: 'Heights', value: '300mm – 1200mm', variant: 'neutral' },
          { label: 'Impact', value: 'IK08 vandal resistant', variant: 'warm' }
        ],
        technicalDetails: [
          { label: 'Materials', value: 'Die-cast aluminium, stainless steel' },
          { label: 'Finish', value: 'Dark Grey, Sanded Black, Light Grey' },
          { label: 'Distribution', value: '360° omni or directional louvre' },
          { label: 'Foundation', value: 'Bolt-down base plate included' }
        ],
        categorySlug: 'bollard-light',
        benefits: ['Pedestrian safety', 'Architectural design', 'Vandal resistant']
      },
      {
        id: 'inground-uplight',
        title: 'Inground & Uplight Systems',
        kicker: 'ZONE 03',
        intent: 'Recessed ground fixtures for tree uplighting and architectural accent',
        story: 'The RIBE and VEJLE inground series offer precision uplighting from flush-mounted stainless steel housings. IP67-IP68 rated with walk-over and drive-over options. Adjustable tilt mechanisms allow precise beam aiming for tree canopy illumination, column washing, and signage highlighting. Available with honeycomb anti-glare louvres for pedestrian comfort.',
        primaryImage: '/applications/outdoor-guide/inground-zone.jpg',
        specs: [
          { label: 'Power Range', value: '6W – 54W', variant: 'neutral' },
          { label: 'IP Rating', value: 'IP67 – IP68', variant: 'warm' },
          { label: 'Beam Angles', value: '15° – 60°', variant: 'neutral' },
          { label: 'Load Rating', value: 'Walk-over / Drive-over', variant: 'warm' }
        ],
        technicalDetails: [
          { label: 'Housing', value: '316 stainless steel, anti-corrosion' },
          { label: 'Lens', value: 'Tempered glass, anti-slip texture' },
          { label: 'Tilt', value: 'Adjustable 0°-15° aiming mechanism' },
          { label: 'Anti-Glare', value: 'Honeycomb louvre option' }
        ],
        categorySlug: 'inground-light',
        benefits: ['Flush installation', 'Tree & column uplighting', 'Heavy-duty load rating']
      },
      {
        id: 'garden-landscape',
        title: 'Garden & Landscape Lighting',
        kicker: 'ZONE 04',
        intent: 'Spike-mounted fixtures for garden beds, hedges, and landscape features',
        story: 'The CALGARY and ZEBALLOS garden spike lights provide flexible landscape illumination. Simply push into soft ground to highlight planting beds, sculptural features, and water elements. IP65 rated with adjustable heads for precise aiming. Available in black and dark grey finishes to blend naturally with garden environments.',
        primaryImage: '/applications/outdoor-guide/garden-zone.jpg',
        specs: [
          { label: 'Power Range', value: '3W – 12W', variant: 'neutral' },
          { label: 'IP Rating', value: 'IP65', variant: 'warm' },
          { label: 'Beam Angles', value: 'Diffused / 24° / 45°', variant: 'neutral' },
          { label: 'Mounting', value: 'Ground spike + base plate', variant: 'warm' }
        ],
        technicalDetails: [
          { label: 'Head', value: 'Adjustable tilt for aiming' },
          { label: 'Spike', value: 'Stainless steel, 200mm length' },
          { label: 'Cable', value: '1m lead with IP68 connector' },
          { label: 'Finish', value: 'Black, Dark Grey powder coat' }
        ],
        categorySlug: 'garden-light',
        benefits: ['Easy repositioning', 'Feature highlighting', 'No-dig installation']
      },
      {
        id: 'wall-facade',
        title: 'Wall & Facade Wash Lighting',
        kicker: 'ZONE 05',
        intent: 'Architectural wall-mounted fixtures for building perimeters and entrances',
        story: 'From the minimalist FERNIE and KENORA to the decorative EIBAR and HUESCA, wall-mounted luminaires define building character after dark. Up/down light distribution creates dramatic facade textures while providing functional entrance illumination. Die-cast aluminium with multiple finish options coordinates with any architectural style.',
        primaryImage: '/applications/outdoor-guide/wall-zone.jpg',
        specs: [
          { label: 'Power Range', value: '2W – 24W', variant: 'neutral' },
          { label: 'IP Rating', value: 'IP65', variant: 'warm' },
          { label: 'Distribution', value: 'Up, Down, or Up/Down', variant: 'neutral' },
          { label: 'Finishes', value: 'Dark Grey, Silver, Graphite', variant: 'warm' }
        ],
        technicalDetails: [
          { label: 'Housing', value: 'Die-cast aluminium, sealed' },
          { label: 'Optics', value: 'Asymmetric wash / symmetric spot' },
          { label: 'Mounting', value: 'Wall bracket with concealed fixings' },
          { label: 'Wiring', value: 'Rear or bottom cable entry' }
        ],
        categorySlug: 'wall-light',
        benefits: ['Architectural character', 'Entrance definition', 'Facade texture creation']
      },
      {
        id: 'step-linear',
        title: 'Step & Linear Recessed Lighting',
        kicker: 'ZONE 06',
        intent: 'Recessed linear fixtures for steps, ramps, and architectural details',
        story: 'The QUEBEC, SCOTIA, DIKON and GLENORA series provide continuous linear illumination recessed into walls, steps, and paving. Low-profile aluminium housings sit flush with surfaces to create glowing guide lines and accent details. Warm 3000K output provides comfortable wayfinding for stairs, ramps, and terraces.',
        primaryImage: '/applications/outdoor-guide/linear-zone.jpg',
        specs: [
          { label: 'Power', value: '3W – 22.5W per unit', variant: 'neutral' },
          { label: 'IP Rating', value: 'IP65 – IP67', variant: 'warm' },
          { label: 'Profile', value: 'Ultra-slim recessed', variant: 'neutral' },
          { label: 'Lengths', value: '200mm – 1000mm', variant: 'warm' }
        ],
        technicalDetails: [
          { label: 'Housing', value: 'Extruded aluminium profile' },
          { label: 'Diffuser', value: 'Opal PMMA, even light distribution' },
          { label: 'Connection', value: 'End-to-end linkable' },
          { label: 'Installation', value: 'Plaster-in or retrofit bracket' }
        ],
        categorySlug: 'linear-light',
        benefits: ['Step safety', 'Architectural wayfinding', 'Continuous light lines']
      }
    ],
    projects: [
      {
        id: 'facade-commercial',
        name: 'Commercial Facade',
        location: 'Urban Commercial District',
        image: '/applications/outdoor-guide/projects/facade-lighting.jpg',
        description: 'High-power OVIEDO projectors illuminate a multi-storey commercial facade with precision beam control. Narrow 8° spots highlight architectural columns while 45° floods wash the full elevation.',
        taggedFamilies: ['OVIEDO', 'RIBE'],
        categories: ['Facade Projectors', 'Inground Uplights'],
        highlight: 'IP68 projectors withstand coastal salt spray environment'
      },
      {
        id: 'garden-landscape',
        name: 'Landscape Garden',
        location: 'Residential Estate',
        image: '/applications/outdoor-guide/projects/garden-landscape.jpg',
        description: 'CALGARY spike lights accent planting beds and sculptural features across a landscaped residential garden. Warm 3000K output creates an inviting evening atmosphere.',
        taggedFamilies: ['CALGARY', 'ZEBALLOS'],
        categories: ['Garden Spike Lights', 'Landscape Accent'],
        highlight: 'Repositionable spike mounting for seasonal garden changes'
      },
      {
        id: 'pathway-park',
        name: 'Public Park Pathway',
        location: 'Urban Park & Promenade',
        image: '/applications/outdoor-guide/projects/pathway-bollard.jpg',
        description: 'ALTON and RAMSEY bollards guide pedestrians along a public park pathway. IK08 impact-resistant housings withstand high-traffic urban environments.',
        taggedFamilies: ['ALTON', 'RAMSEY', 'CASTLE'],
        categories: ['Bollard Lights', 'Pathway Guidance'],
        highlight: 'IK08 vandal-resistant for public spaces'
      },
      {
        id: 'architectural-detail',
        name: 'Architectural Feature Wall',
        location: 'Mixed-Use Development',
        image: '/applications/outdoor-guide/projects/architectural.jpg',
        description: 'Precision projectors create dramatic up-wash effects on textured stone facades. Multiple beam angles layer narrow spot and wide flood for depth and dimension.',
        taggedFamilies: ['OVIEDO', 'FERNIE'],
        categories: ['Facade Projectors', 'Wall Lights'],
        highlight: 'Multi-angle layered lighting creates facade depth'
      },
      {
        id: 'urban-plaza',
        name: 'Urban Plaza',
        location: 'City Centre Public Space',
        image: '/applications/outdoor-guide/projects/urban-plaza.jpg',
        description: 'A combination of bollard pathway lights and recessed inground uplights transforms a city centre plaza after dark. Walk-over rated RIBE ingrounds uplight mature trees.',
        taggedFamilies: ['RIBE', 'CASTLE', 'DIKON'],
        categories: ['Inground Uplights', 'Bollards', 'Step Lights'],
        highlight: 'Walk-over and drive-over rated for public hardscape'
      },
      {
        id: 'wall-accent',
        name: 'Entrance & Wall Accent',
        location: 'Hospitality Venue',
        image: '/applications/outdoor-guide/projects/wall-accent.jpg',
        description: 'FERNIE and KENORA wall lights define building entrances with warm up/down light patterns. Coordinated Dark Grey finish ties the lighting into the architectural material palette.',
        taggedFamilies: ['FERNIE', 'KENORA', 'LUBLIN'],
        categories: ['Wall Lights', 'Entrance Accent'],
        highlight: 'Coordinated finish palette across all fixture types'
      },
      {
        id: 'step-terrace',
        name: 'Terrace Step Lighting',
        location: 'Residential & Commercial',
        image: '/applications/outdoor-guide/projects/step-linear.jpg',
        description: 'QUEBEC and SCOTIA recessed step lights provide safe wayfinding along outdoor staircases and terraces. Flush-mounted aluminium housings and opal diffusers create soft, glare-free guide lines.',
        taggedFamilies: ['QUEBEC', 'SCOTIA', 'GLENORA'],
        categories: ['Step Lights', 'Linear Recessed'],
        highlight: 'Flush installation for trip-free stairway safety'
      },
      {
        id: 'tree-uplight',
        name: 'Tree & Column Uplighting',
        location: 'Landscape & Civic',
        image: '/applications/outdoor-guide/projects/inground-uplight.jpg',
        description: 'VEJLE high-power inground fixtures uplight mature trees and architectural columns with adjustable tilt mechanisms. IP68 rated stainless steel housings sit flush with paving for a clean daytime appearance.',
        taggedFamilies: ['VEJLE', 'RIBE'],
        categories: ['Inground Uplights', 'Tree Lighting'],
        highlight: 'IP68 stainless steel for permanent ground installation'
      },
      {
        id: 'heritage-building',
        name: 'Heritage Building',
        location: 'Conservation Area',
        image: '/applications/outdoor-guide/projects/heritage.jpg',
        description: 'Sensitive facade lighting of a heritage building using discreet wall-mounted luminaires and concealed ground-recessed projectors. Warm 2700K CCT preserves the character of historic stonework.',
        taggedFamilies: ['FERNIE', 'OVIEDO', 'RIBE'],
        categories: ['Wall Lights', 'Projectors', 'Inground'],
        highlight: '2700K extra-warm CCT for heritage stonework'
      }
    ]
  }
};
