# Fluid Intelligence — isolated review

Design: bright porcelain, cobalt, violet, mint and peach; editorial identity, portrait, original visual study, ventures, selected engineering, ecosystem, career journey, illustrative lab, personal worlds, journal and contact. Existing 10 HTML routes and canonicals retained. Local DM Sans (OFL) and static assets; no paid API or backend. Original portrait retained, AI-assisted background/lighting refinement separately stored; founder should approve likeness before publication. Journal passages are proposed editorial copy, not evidence of published articles. Art is original generated conceptual art, not an actual installation.

## Acceptance matrix
| # | Gate | Evidence / status |
|---|---|---|
| 1 | Desktop composition | Review preview; 1440px CI screenshot |
| 2 | Tablet composition | 768px CI screenshot |
| 3 | Mobile composition | 320px and 390px CI screenshots |
| 4 | Portrait and art | Original retained, optimized edit and original art integrated |
| 5 | Typography, spacing, color | Local font, responsive design tokens; visual review required |
| 6 | Overflow | Browser regression across 40 route/viewport combinations |
| 7 | Hover, focus, press | Scoped CSS and accessible focus states |
| 8 | Navigation/back | Existing routes and fragments checked statically; real-browser navigation |
| 9 | Rapid interaction | No animation queue or continuous JS animation; manual review required |
| 10 | Touch and keyboard | Native buttons, search Escape, 44px primary controls; browser regression |
| 11 | Reduced motion | OS setting and persistent toggle; regression |
| 12 | Readability and contrast | Contrast-oriented palette; Lighthouse and manual review |
| 13 | Screen reader semantics | Landmarks, headings, labels, status regions; assistive-technology review pending |
| 14 | No flashing or disruptive motion | No authored infinite animation; reduced motion cancels transitions |
| 15 | Browser compatibility | Chromium CI; real Safari/Firefox verification pending |
| 16 | Local links and routes | Static check passed for ten pages and 210 local references |
| 17 | Performance | Individual asset budget static pass; Lighthouse job; field data unavailable |
| 18 | Metadata / previews | Static canonical/person metadata, social-card dimensions retained |
| 19 | Verified information and assets | Content JSON preserved, original photo preserved; approve new editorial wording |
| 20 | Isolation and approval | Separate preview branch; no main merge or live domain change permitted |

CI browser and Lighthouse results are evidence only after the workflow completes. This matrix does not claim visual or assistive technology checks that have not occurred.

## Fluid Precision refinement

- Canonical brand files: `UrjaOS/UrjaOS` main, `apps/web/public/brand/symbol.svg` (Git blob `b7c622e2b925056cbe8453bbe410deb794e14e02`) and `wordmark.svg` (Git blob `33bfd92f94e0f400bfb6ccb7c695f22ae8c4ae1f`). Byte-identical assets are used for the header, favicon, proof strip, portrait detail, venture and ecosystem. Personal name remains the site identity.
- Scrolling stays native: anchor smooth behavior, responsive sticky-header offset, no wheel/touch interception, no frame-by-frame JavaScript scroll loop. A two-pixel progress line uses native scroll timeline where supported; no indicator where unsupported or when motion is reduced. Removed expensive sticky header backdrop filter. Subtle one-time headings only, not full cards, and no entrance on first viewport.
- Section navigation, consistent section rhythm, card geometry, readable text wrapping, calm interaction timing and official emerald accent for ecosystem cards.
- Regression: native anchor offset, wheel movement, back-to-top, reduced-motion behavior, actual logo decoding, four viewports across ten routes. Full-page screenshot evidence for three principal routes at 390 and 1440 px. Actual CI outcome is recorded in the PR workflow, not assumed.

## Release motion pass
- Removed section-reveal observers and Web Animations API entrance effects entirely: the content is always fully readable, with no scroll-time JavaScript, layout reads, or animation queues. Native CSS scroll progress remains optional and reduced motion respected.
- Removed large shadow interpolation and search backdrop blur, kept short intentional transform and color feedback, stabilized the desktop ecosystem panel, and asynchronously decoded lazy engineering images.
- Added repeated wheel direction-change regression. Actual frame rate depends on browser, device, refresh rate, and workload; 500 FPS is not a guaranteed or meaningful browser target.
- Sangam authorized merging to main after quality verification. Existing automatic hosting integration may publish from main; do not alter hosting or DNS configuration.

## Project curation
- EMBER Athletic Club replaces Walsong Fit visually; verified private repository README identifies the live founder-edition endpoint. The new canonical case is /projects/ember.html; the old path remains a noindex compatibility page. No private repository link or member data is exposed.
- SolarScope and HydroScope are named explicitly with preliminary-study limitations; only their existing public UrjaOS workspaces are linked. JanataOS, NepalKhata and AbroadMitra are selected public repositories with reviewed README context. Other legacy case studies remain accessible by URL but are not promoted.
