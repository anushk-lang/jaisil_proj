{
  "brand_attributes": {
    "tone": [
      "premium",
      "architectural-minimal",
      "Swiss-structured",
      "Dubai/UAE warmth (brass accent)",
      "B2B decisive + technical"
    ],
    "design_metaphor": "Light behaves as the interaction language: scanning beams, soft glows, crisp shadows. UI should feel like an architectural plan sheet + premium material samples.",
    "success_actions": [
      "Find a system family fast",
      "Configure a complete modular system (fixtures + tracks + drivers + connectors + accessories)",
      "Generate a clean BOM/spec sheet",
      "Export quote/technical documentation"
    ]
  },

  "information_architecture": {
    "global_nav": {
      "pattern": "Left rail (desktop) + top bar (mobile)",
      "primary_items": [
        "Catalog",
        "Systems",
        "Quotes",
        "Projects",
        "Support/Docs"
      ],
      "persistent_utilities": [
        "Search",
        "Saved configurations",
        "Recently viewed families",
        "Account"
      ]
    },
    "catalog_landing": {
      "goal": "Browse by SYSTEM FAMILY, not parts.",
      "layout": "Family grid (bento) + left filters",
      "family_card_contents": [
        "Family name (ARRAY / OMNIA / ILUME...)",
        "System summary (1 sentence)",
        "Supported mounting/track types chips",
        "# fixtures / # accessories / # drivers counts",
        "Primary CTA: Configure system"
      ],
      "filters": [
        "Application (office/retail/hospitality)",
        "Mounting (recessed/surface/suspended)",
        "Optics/beam",
        "CCT/CRI",
        "IP rating",
        "Control protocol",
        "Availability/lead time"
      ],
      "search_behavior": "Search queries map to family first; parts appear only as compatible options within a family detail/configurator. Autocomplete groups results by Family > Fixture types > Options.",
      "do_not_do": [
        "Do not list connectors/drivers/tracks as standalone products in the main catalog grid.",
        "Do not expose raw SKU soup; keep SKUs in spec panels + BOM only."
      ]
    },
    "family_detail": {
      "goal": "Explain the modular system and funnel into configurator.",
      "sections": [
        "Hero: family overview + key specs",
        "System map: Fixtures ↔ Accessories ↔ Tracks ↔ Drivers ↔ Connectors",
        "Popular presets (chips): ‘Office linear’, ‘Retail accent’, ‘Wallwash’",
        "Technical downloads: IES/LDT, cut sheets",
        "Start configuration CTA"
      ],
      "system_map_pattern": "Interactive node/edge diagram (simple 2D) + list view fallback for accessibility. Nodes are categories; edges show compatibility rules."
    },
    "configurator": {
      "pattern": "3-panel builder (desktop) / stepper (mobile)",
      "desktop_layout": {
        "left_panel": "Option navigator (category stepper + filters)",
        "center_panel": "Real-time visualization canvas (2D plan + elevation toggle)",
        "right_panel": "System summary: selected modules, warnings, BOM preview, price placeholder"
      },
      "mobile_layout": {
        "pattern": "Full-width stepper with sticky bottom bar",
        "sticky_bar": [
          "Current step",
          "Progress",
          "BOM count",
          "Continue / Review"
        ]
      },
      "steps": [
        {
          "id": "step-1-fixtures",
          "title": "Select fixtures",
          "outputs": [
            "Fixture type",
            "Length/segment",
            "Lumen package",
            "CCT/CRI",
            "Optic",
            "Finish"
          ]
        },
        {
          "id": "step-2-track-mounting",
          "title": "Choose track & mounting",
          "outputs": [
            "Track family",
            "Mounting",
            "Run length",
            "Corners/joins"
          ]
        },
        {
          "id": "step-3-power-drivers",
          "title": "Power & drivers",
          "outputs": [
            "Driver type",
            "Dimming protocol",
            "Load calc validation"
          ]
        },
        {
          "id": "step-4-connectors",
          "title": "Connectors",
          "outputs": [
            "Feed",
            "Joiners",
            "End caps",
            "Polarity"
          ]
        },
        {
          "id": "step-5-accessories",
          "title": "Accessories",
          "outputs": [
            "Compatible add-ons (auto-filtered)",
            "Optional upgrades"
          ]
        },
        {
          "id": "step-6-review",
          "title": "Review & export",
          "outputs": [
            "BOM",
            "Spec summary",
            "Export quote",
            "Save configuration"
          ]
        }
      ],
      "compatibility_logic_ui": {
        "source_of_truth": "Backend accessory_matcher + configurator fields",
        "ui_patterns": [
          "Auto-prune incompatible options (disabled with reason tooltip)",
          "Inline ‘Why not compatible?’ drawer",
          "Validation banner with ‘Fix now’ deep links"
        ],
        "status_states": [
          "valid",
          "needs-attention (amber)",
          "invalid (red, blocks export)",
          "informational (blue)"
        ]
      }
    },
    "configuration_summary": {
      "layout": "Two-column: left = BOM table, right = spec cards + exports",
      "b2b_expectations": [
        "BOM is scannable, sortable, exportable",
        "Show totals (wattage, length, drivers count)",
        "Show compliance notes + installation constraints"
      ]
    },
    "quote_export": {
      "exports": [
        "PDF cut sheet bundle",
        "CSV BOM",
        "JSON configuration payload",
        "Optional: Revit family link placeholders"
      ],
      "auditability": "Every export stamped with config ID + timestamp + family + revision number."
    }
  },

  "visual_personality": {
    "style_fusion": "Swiss grid + premium materials (brass) + ‘light beam’ micro-interactions. Keep surfaces mostly solid; use mild warm overlays only in hero/section backgrounds (<=20% viewport).",
    "layout_principles": [
      "Left-aligned content, generous whitespace",
      "Hairline borders + soft shadows",
      "Bento grid for family cards",
      "Dense technical data in tables; summaries in cards"
    ]
  },

  "design_tokens": {
    "note": "Project already defines many CSS variables in /frontend/src/index.css. Extend (do not fight) current theme: Satoshi + Inter, accent ~ #C89968.",
    "css_custom_properties": {
      "add_to_root": {
        "--accent-brass": "34 34% 65%",
        "--accent-brass-2": "32 42% 58%",
        "--ink": "0 0% 10%",
        "--paper": "0 0% 100%",
        "--plan": "40 20% 97%",
        "--hairline": "0 0% 90%",
        "--focus": "34 34% 65%",
        "--success": "145 45% 33%",
        "--warning": "35 90% 45%",
        "--info": "200 65% 45%"
      },
      "shadows": {
        "--shadow-xs": "0 1px 2px rgba(0,0,0,0.06)",
        "--shadow-sm": "0 6px 18px rgba(0,0,0,0.08)",
        "--shadow-glow": "0 0 0 1px hsl(var(--accent) / 0.25), 0 12px 34px rgba(0,0,0,0.10)"
      },
      "radius": {
        "--radius-card": "10px",
        "--radius-control": "8px",
        "--radius-chip": "9999px"
      },
      "spacing": {
        "--space-1": "4px",
        "--space-2": "8px",
        "--space-3": "12px",
        "--space-4": "16px",
        "--space-6": "24px",
        "--space-8": "32px",
        "--space-12": "48px"
      }
    },
    "tailwind_usage_notes": {
      "container": "Use `max-w-screen-2xl mx-auto px-4 sm:px-6 lg:px-8` but do NOT center text globally.",
      "cards": "Prefer `border border-border bg-card/90 backdrop-blur-[2px] shadow-[var(--shadow-xs)] hover:shadow-[var(--shadow-sm)]`",
      "brass_accent": "Use `text-[hsl(var(--accent))]` or `bg-[hsl(var(--accent)/0.12)]` for subtle fills."
    }
  },

  "typography": {
    "fonts": {
      "display": "Satoshi (already imported via Fontshare)",
      "body": "Inter (already imported)",
      "mono": "IBM Plex Mono (already referenced)"
    },
    "hierarchy": {
      "h1": "text-4xl sm:text-5xl lg:text-6xl (already via clamp in index.css)",
      "h2": "text-base md:text-lg (for subheading lines only; keep modest)",
      "section_titles": "Use h2/h3 tokens with Satoshi 600",
      "data": "Use `font-mono text-xs` for SKUs and driver codes"
    },
    "b2b_content_rules": [
      "Use typographic ‘kickers’ (uppercase, letter spacing) for technical sections: ‘POWER’, ‘MOUNTING’, ‘OUTPUT’.",
      "Avoid bold paragraphs; instead use callout cards or definition lists."
    ]
  },

  "color_system": {
    "palette": {
      "background": "White paper + warm plan tint",
      "foreground": "Deep charcoal",
      "accent": "Warm brass (#C89968 approx; already represented by --accent HSL)",
      "supporting": [
        "Muted warm gray",
        "Cool info blue for validation hints"
      ]
    },
    "allowed_gradients": {
      "rule": "Gradients only for section backgrounds, max 20% viewport, never on text-heavy areas.",
      "hero_background": "linear-gradient(135deg, hsl(184 64% 96%) 0%, hsl(40 33% 98%) 55%, hsl(34 100% 96%) 100%) (already used as .admin-gradient-header)",
      "decorative_overlay": "radial-gradient(circle at 20% 10%, hsl(var(--accent)/0.10), transparent 45%)"
    }
  },

  "components": {
    "component_path": {
      "layout_shell": [
        "/app/frontend/src/components/ui/navigation-menu.jsx",
        "/app/frontend/src/components/ui/breadcrumb.jsx",
        "/app/frontend/src/components/ui/sheet.jsx",
        "/app/frontend/src/components/ui/scroll-area.jsx",
        "/app/frontend/src/components/ui/separator.jsx"
      ],
      "catalog": [
        "/app/frontend/src/components/ui/card.jsx",
        "/app/frontend/src/components/ui/badge.jsx",
        "/app/frontend/src/components/ui/input.jsx",
        "/app/frontend/src/components/ui/command.jsx",
        "/app/frontend/src/components/ui/pagination.jsx",
        "/app/frontend/src/components/ui/tabs.jsx"
      ],
      "filters": [
        "/app/frontend/src/components/ui/accordion.jsx",
        "/app/frontend/src/components/ui/checkbox.jsx",
        "/app/frontend/src/components/ui/slider.jsx",
        "/app/frontend/src/components/ui/switch.jsx",
        "/app/frontend/src/components/ui/select.jsx"
      ],
      "configurator": [
        "/app/frontend/src/components/ui/resizable.jsx",
        "/app/frontend/src/components/ui/tabs.jsx",
        "/app/frontend/src/components/ui/collapsible.jsx",
        "/app/frontend/src/components/ui/drawer.jsx",
        "/app/frontend/src/components/ui/dialog.jsx",
        "/app/frontend/src/components/ui/tooltip.jsx",
        "/app/frontend/src/components/ui/progress.jsx"
      ],
      "tables_and_export": [
        "/app/frontend/src/components/ui/table.jsx",
        "/app/frontend/src/components/ui/dropdown-menu.jsx",
        "/app/frontend/src/components/ui/button.jsx",
        "/app/frontend/src/components/ui/sonner.jsx"
      ],
      "forms": [
        "/app/frontend/src/components/ui/form.jsx",
        "/app/frontend/src/components/ui/label.jsx",
        "/app/frontend/src/components/ui/textarea.jsx"
      ]
    },
    "buttons": {
      "primary": {
        "style": "Professional / Luxury hybrid: rounded-md (8-10px), solid charcoal fill, brass focus ring",
        "tailwind": "rounded-[var(--radius-control)] bg-foreground text-background hover:bg-foreground/90 focus-visible:ring-2 focus-visible:ring-[hsl(var(--accent))] focus-visible:ring-offset-2",
        "micro_interaction": "active scale(0.98) only; no bouncy easing"
      },
      "secondary": {
        "style": "Plan-sheet button: subtle border + warm hover wash",
        "tailwind": "rounded-[var(--radius-control)] border border-border bg-background hover:bg-[hsl(var(--accent)/0.08)]",
        "micro_interaction": "border-color + background-color transition only"
      },
      "ghost": {
        "style": "Text button for technical links",
        "tailwind": "bg-transparent hover:bg-muted"
      }
    },
    "chips": {
      "use": "For presets, mounting types, optics tags",
      "tailwind": "rounded-full border border-border px-3 py-1 text-xs tracking-wide"
    },
    "data_density_controls": {
      "pattern": "Density toggle (Comfort / Compact) for BOM tables",
      "implementation": "Use ToggleGroup + store preference in localStorage."
    }
  },

  "configurator_visualization": {
    "approach": "Start with performant 2D SVG plan view (React render) + optional simple 3D later.",
    "2d_plan": {
      "why": "Fast, readable, prints well, accessible with labels.",
      "elements": [
        "Track line segments",
        "Nodes for connectors",
        "Fixture modules as ticks/blocks",
        "Dimension annotations",
        "Warnings (amber) overlays"
      ],
      "interaction": [
        "Hover highlights compatible zones",
        "Click module to edit its options",
        "Drag to reorder segments (desktop only)"
      ]
    },
    "optional_3d": {
      "library": "@react-three/fiber (only if needed)",
      "rule": "Provide fallback to 2D for mobile/low-power devices."
    }
  },

  "motion_micro_interactions": {
    "principles": [
      "Motion like light: soft fade, gentle scan, short durations",
      "No universal transitions; animate only explicit properties",
      "Respect prefers-reduced-motion"
    ],
    "recommended_library": {
      "name": "framer-motion",
      "install": "npm i framer-motion",
      "use_cases": [
        "Family card entrance (stagger)",
        "Step transitions in configurator",
        "Right panel BOM preview update crossfade"
      ]
    },
    "signature_effect": {
      "light_scan_hover": "Use existing .icon-card / .icon-container scan beam pattern for family cards + preset tiles.",
      "dont": "Do not add glow everywhere; keep it for key cards and configurator canvas."
    }
  },

  "responsive_strategy": {
    "mobile_first": {
      "catalog": "2-col family grid, filters in Sheet (slide-over)",
      "family_detail": "Hero + sticky ‘Configure’ button",
      "configurator": "Stepper + bottom sheet for summary/BOM preview",
      "tables": "Use horizontal ScrollArea + column pinning (first column) where feasible"
    },
    "breakpoints": {
      "sm": "chips wrap, single column detail",
      "md": "2-panel configurator (options + viz)",
      "lg": "3-panel configurator",
      "xl": "dense BOM + spec side-by-side"
    }
  },

  "accessibility": {
    "wcag": "AA",
    "requirements": [
      "Focus-visible rings must be clear (use brass ring + offset)",
      "Do not rely on color alone for validation; include icons + text",
      "All diagrams have list fallback",
      "Tables have proper headers and caption summary",
      "Keyboard navigation for option lists + steppers"
    ]
  },

  "testing_attributes": {
    "rule": "All interactive and key informational elements MUST include data-testid in kebab-case.",
    "examples": [
      "data-testid=\"catalog-family-search-input\"",
      "data-testid=\"family-card-configure-button\"",
      "data-testid=\"configurator-step-fixtures\"",
      "data-testid=\"bom-export-csv-button\"",
      "data-testid=\"compatibility-warning-banner\""
    ]
  },

  "image_urls": [
    {
      "category": "catalog_hero",
      "description": "Minimal architectural lighting mood shot (hero background). Use with low opacity and overlay for readability.",
      "urls": [
        "https://images.unsplash.com/photo-1606746977360-8c4bc10d3573?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjAzMjV8MHwxfHNlYXJjaHwyfHxhcmNoaXRlY3R1cmFsJTIwbGlnaHRpbmclMjB0cmFjayUyMHN5c3RlbSUyMG1pbmltYWwlMjBwcm9kdWN0JTIwcGhvdG9ncmFwaHl8ZW58MHx8fG9yYW5nZXwxNzczNjMwNjIxfDA&ixlib=rb-4.1.0&q=85",
        "https://images.unsplash.com/photo-1549206361-0f171c2b5313?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzF8MHwxfHNlYXJjaHwzfHxtaW5pbWFsaXN0JTIwbW9kZXJuJTIwYXJjaGl0ZWN0dXJlJTIwaW50ZXJpb3IlMjBsaWdodGluZyUyMGxpbmVhcnxlbnwwfHx8YmxhY2tfYW5kX3doaXRlfDE3NzM2MzA2MjZ8MA&ixlib=rb-4.1.0&q=85"
      ]
    },
    {
      "category": "family_cards",
      "description": "Use as subtle thumbnail crops or abstract material shots (avoid busy scenes).",
      "urls": [
        "https://images.unsplash.com/photo-1604610728890-6f4b631ed081?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjAzMjV8MHwxfHNlYXJjaHwzfHxhcmNoaXRlY3R1cmFsJTIwbGlnaHRpbmclMjB0cmFjayUyMHN5c3RlbSUyMG1pbmltYWwlMjBwcm9kdWN0JTIwcGhvdG9ncmFwaHl8ZW58MHx8fG9yYW5nZXwxNzczNjMwNjIxfDA&ixlib=rb-4.1.0&q=85",
        "https://images.unsplash.com/photo-1620283991589-a140ecc4889c?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzF8MHwxfHNlYXJjaHwxfHxtaW5pbWFsaXN0JTIwbW9kZXJuJTIwYXJjaGl0ZWN0dXJlJTIwaW50ZXJpb3IlMjBsaWdodGluZyUyMGxpbmVhcnxlbnwwfHx8YmxhY2tfYW5kX3doaXRlfDE3NzM2MzA2MjZ8MA&ixlib=rb-4.1.0&q=85"
      ]
    },
    {
      "category": "materials_texture",
      "description": "Brass texture used as 5–8% opacity overlay or in small details (dividers, preview blocks).",
      "urls": [
        "https://images.unsplash.com/photo-1517196084897-498e0abd7c2d?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjA2MDV8MHwxfHNlYXJjaHwyfHxicmFzcyUyMG1ldGFsJTIwdGV4dHVyZSUyMHdhcm0lMjBtaW5pbWFsfGVufDB8fHxvcmFuZ2V8MTc3MzYzMDYzM3ww&ixlib=rb-4.1.0&q=85"
      ]
    }
  ],

  "instructions_to_main_agent": {
    "non_breaking_requirement": "Do not break existing /products/catalog. Add a new ‘Systems’ entry point that groups by family; keep old route accessible (maybe behind ‘All SKUs’ advanced view).",
    "data_modeling_guidance": [
      "Family is the primary entity in UI. Build a FamilyCard by aggregating products by `family` field.",
      "Within configurator, treat fixtures/tracks/drivers/connectors/accessories as steps that query compatible subsets.",
      "Expose individual SKUs only inside option pickers and BOM table.",
      "Use backend accessory_matcher reasoning messages to populate ‘Why incompatible?’ tooltips/drawers."
    ],
    "ui_scaffolds_js": {
      "family_card": "Use Card + Badge + Button; apply existing .icon-card hover style. Ensure `data-testid=\"family-card\"` on container and `data-testid=\"family-card-configure-button\"` on CTA.",
      "configurator_shell": "Use ResizablePanelGroup for desktop; Sheet/Drawer for mobile summary. Keep center canvas in a Card with subtle border.",
      "bom_table": "Use Table component; add density ToggleGroup; add export DropdownMenu with CSV/PDF actions and `data-testid` on each menu item."
    },
    "performance": [
      "Prefer virtualized lists (if needed) for large option sets; otherwise paginate.",
      "Use Skeleton for catalog/family detail loading states.",
      "Avoid heavy 3D until 2D plan view is validated."
    ],
    "micro_interactions": [
      "Reuse the scan-beam hover from index.css (.icon-card/.icon-container) for family cards and preset tiles.",
      "Use shimmer skeleton already defined (.animate-shimmer)."
    ]
  },

  "append_general_ui_ux_design_guidelines": "<General UI UX Design Guidelines>  \n    - You must **not** apply universal transition. Eg: `transition: all`. This results in breaking transforms. Always add transitions for specific interactive elements like button, input excluding transforms\n    - You must **not** center align the app container, ie do not add `.App { text-align: center; }` in the css file. This disrupts the human natural reading flow of text\n   - NEVER: use AI assistant Emoji characters like`🤖🧠💭💡🔮🎯📚🎭🎬🎪🎉🎊🎁🎀🎂🍰🎈🎨🎰💰💵💳🏦💎🪙💸🤑📊📈📉💹🔢🏆🥇 etc for icons. Always use **FontAwesome cdn** or **lucid-react** library already installed in the package.json\n\n **GRADIENT RESTRICTION RULE**\nNEVER use dark/saturated gradient combos (e.g., purple/pink) on any UI element.  Prohibited gradients: blue-500 to purple 600, purple 500 to pink-500, green-500 to blue-500, red to pink etc\nNEVER use dark gradients for logo, testimonial, footer etc\nNEVER let gradients cover more than 20% of the viewport.\nNEVER apply gradients to text-heavy content or reading areas.\nNEVER use gradients on small UI elements (<100px width).\nNEVER stack multiple gradient layers in the same viewport.\n\n**ENFORCEMENT RULE:**\n    • Id gradient area exceeds 20% of viewport OR affects readability, **THEN** use solid colors\n\n**How and where to use:**\n   • Section backgrounds (not content backgrounds)\n   • Hero section header content. Eg: dark to light to dark color\n   • Decorative overlays and accent elements only\n   • Hero section with 2-3 mild color\n   • Gradients creation can be done for any angle say horizontal, vertical or diagonal\n\n- For AI chat, voice application, **do not use purple color. Use color like light green, ocean blue, peach orange etc**\n\n</Font Guidelines>\n\n- Every interaction needs micro-animations - hover states, transitions, parallax effects, and entrance animations. Static = dead. \n   \n- Use 2-3x more spacing than feels comfortable. Cramped designs look cheap.\n\n- Subtle grain textures, noise overlays, custom cursors, selection states, and loading animations: separates good from extraordinary.\n   \n- Before generating UI, infer the visual style from the problem statement (palette, contrast, mood, motion) and immediately instantiate it by setting global design tokens (primary, secondary/accent, background, foreground, ring, state colors), rather than relying on any library defaults. Don't make the background dark as a default step, always understand problem first and define colors accordingly\n    Eg: - if it implies playful/energetic, choose a colorful scheme\n           - if it implies monochrome/minimal, choose a black–white/neutral scheme\n\n**Component Reuse:**\n\t- Prioritize using pre-existing components from src/components/ui when applicable\n\t- Create new components that match the style and conventions of existing components when needed\n\t- Examine existing components to understand the project's component patterns before creating new ones\n\n**IMPORTANT**: Do not use HTML based component like dropdown, calendar, toast etc. You **MUST** always use `/app/frontend/src/components/ui/ ` only as a primary components as these are modern and stylish component\n\n**Best Practices:**\n\t- Use Shadcn/UI as the primary component library for consistency and accessibility\n\t- Import path: ./components/[component-name]\n\n**Export Conventions:**\n\t- Components MUST use named exports (export const ComponentName = ...)\n\t- Pages MUST use default exports (export default function PageName() {...})\n\n**Toasts:**\n  - Use `sonner` for toasts\"\n  - Sonner component are located in `/app/src/components/ui/sonner.tsx`\n\nUse 2–4 color gradients, subtle textures/noise overlays, or CSS-based noise to avoid flat visuals.\n</General UI UX Design Guidelines>"
}
