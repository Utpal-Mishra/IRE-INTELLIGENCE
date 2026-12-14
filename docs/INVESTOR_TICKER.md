# Investor evidence ticker — 14 December 2026

Site-wide moving row directly above the green footer. Twelve unique investor/company names derived from D.cases and D.groupInvestments (Qualcomm alias deduplicated). Source links use the existing reviewed evidence references; title includes source-period context. Includes announced expansions, not a complete list or a claim that announced spend has been realised. No logos, endorsements, prospect entries or new investment estimates. Continuous 48-second leftward animation with equal repeated groups; duplicate is hidden from assistive technologies and contains no interactive links. Pause/play, hover/focus handling, reduced-motion preference, mobile horizontal access and print hiding. Navigation and dataset unchanged. 94 precommit smoke checks passed; hosted browser and exact deployment verification pending.

## Animation refinement
User requested removal of visible Pause ticker button and faster movement. Animation duration halved from 48 to 24 seconds per cycle; continuous linear right-to-left loop retained. No button shown. Hover and focus stop motion temporarily; focus strip and press Space or click its non-link area to toggle persistent motion. Reduced-motion preference remains respected; source links and footer placement unchanged. 94 local scripted checks passed; browser/deployment validation pending.

## Company logos
Replaced text pills with genuine published artwork for the 12 company records, with fixed-size white cards, native colours/proportions, accessible company names, source links and automatic text fallback. Local acquisition uses the source manifest at assets/logos/credits.json. Wikimedia Commons copies identify original corporate marks; Novo uses its official media library (2026 rebrand). Third-party trademark rights remain reserved; no endorsement or direct brand-owner approval claimed. Build fetches missing assets, validates image type and disallows active SVG content; assets are bundled with the site. Logo acquisition report distinguishes downloaded and fallback records. 24s animation, hover/focus and reduced motion preserved. 95 local scripted checks passed. Actual asset retrieval and browser verification pending.

Raster logo optimisation: Novo media asset is resized within a 600 × 240 pixel bounding box, maintaining aspect ratio and original colours/transparency. Vector files unchanged. This reduces load time and permits compact asset persistence.

The full-resolution Novo file was found to exceed Pillow's image safety limit. Official web-sized renditions are used instead, with no safety-limit override. The initial production deployment served 12/12 assets; this follow-up replaces the oversized source with a suitable web rendition.

## Local assets committed
All 12 verified logo binaries committed under assets/logos, 11 original SVGs and the optimized official Novo PNG (15,375 bytes). No third-party requests at runtime. SHA256 and retrieval URLs are recorded in the acquisition report; complete asset coverage required by subsequent builds. Browser validation of optimized assets passed. Trademark/source notice remains on ticker.
