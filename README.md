# Sangam Baral — portfolio

A responsive, static portfolio published on GitHub Pages at
[sangambaral.com.np](https://sangambaral.com.np/).

## Edit and preview

Requires Python 3.12+; no package installation or application backend is needed.

```sh
python scripts/build.py
python scripts/check.py
python -m http.server 4173 --bind 127.0.0.1
```

Open `http://127.0.0.1:4173`.

- `content/profile.json`: profile, professional links and experience.
- `content/projects.json`: curated selection, project order, stacks and source links.
- `content/stories.json`: case-study copy and implementation boundaries.
- `templates/`: homepage and project-page HTML templates.
- `assets/`: CSS, progressive JavaScript enhancements and original SVG illustrations.
- `scripts/build.py`: generates `index.html`, project pages, sitemap and illustrations.
- `scripts/check.py`: verifies content, generated pages, local links and privacy boundaries.

Run the build after content/template changes and commit the generated files with
the source. Root `index.html` is the GitHub Pages entry point. Preserve `CNAME`.
The three PNG sharing cards can be regenerated on Windows with
`powershell -File scripts/social-previews.ps1`.

The homepage introduces both sides of Sangam. `/professional/` contains selected
work, engineering experience and approach; `/personal/` presents owner-supplied
interests in travel, gaming, AI and nature filmmaking. Cross-page navigation uses
real directory routes compatible with GitHub Pages. Existing project URLs remain
available, with backlinks leading to the professional collection.

Project visuals are original **concept illustrations**, not product screenshots.
They contain no customer, traveler, health or plant records. Private projects have
no repository or internal demo links. Do not automatically publish private GitHub
activity or treat planned capabilities as released features.

Public GitHub metadata can inform future editorial updates, but project summaries
remain curated. Add a public demo or resume action only when its destination has
been verified. Review current employment and project statuses when updating content.

## Founder portfolio update — 13 December 2026

The homepage and professional route now feature the UrjaOS ecosystem, a smaller selection of engineering work, and the existing career timeline. Older project URLs are retained for backwards compatibility, but are not promoted in the new navigation. The Atlas and solar preview assets are copied from the owner's UrjaOS design materials; they are labeled as development previews and not live or operational data. UrjaOS Stock is explicitly early-stage. The new scoped stylesheet is `assets/founder.css`. The existing personal route and custom domain remain unchanged.

## Founder portfolio refinement — 13 December 2026

Shared sections: `templates/ventures.html` and `templates/engineering.html`. Verified public venture and module destinations; product maturity is distinct from public availability. Authentic UrjaOS brand and development previews are used with scope labels.

The header includes a direct Ventures link across all routes. Five legacy case studies are kept for URL compatibility but no longer advertised in the sitemap and are marked `noindex, follow`. The selected two case studies link to each other rather than sending visitors into the archive. `scripts/check.py` includes explicit product-link and discovery-boundary assertions.

## Portrait-led founder redesign — 24 December 2026

The overview and professional profile use the owner-supplied WebP photograph
unchanged. The homepage foregrounds software engineering, energy and product
ownership, with a direct credential strip, focus links and the existing case
studies. The public UrjaOS AllData link is included with partial-coverage
qualifications. Print profile opens the browser's native print dialog; all
content and navigation remain available without JavaScript. Existing personal
and project routes, privacy boundaries and custom-domain configuration are
preserved. Keep the source templates and generated pages synchronized.
