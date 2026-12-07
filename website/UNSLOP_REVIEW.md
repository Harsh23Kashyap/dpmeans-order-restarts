# Unslop review

Method: the signs list in Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), checked group by group against the QA screenshots of the first QA run (desktop home, phone at 250% text) and the rerun (tablet at 200% text). Three screenshots opened in total.

## Signs checked and what was found

- Surfaces and color: one warm paper ground and one panel step, no gradients, glows, blobs or glass. The red accent appears on the selected strip row, links and the two filled buttons only. No change needed.
- Type: headings at weight 600, labels in sentence case with no tracking, NMI figures in Menlo with tabular numerals. Found: automatic hyphenation split words such as "lambda" and "orders" across lines in body text. Fixed by turning hyphenation to manual for paragraphs and table cells.
- Icons: none used. No change needed.
- Spacing: steps on a 4px scale; sections separated by hairline rules. Found: page padding of 1.5rem grew to 60px a side at 250% text and squeezed the heading on a phone. Fixed with a padding that scales with the viewport.
- Copy: no greetings, exclamation marks or hype words. Found: the default example read "Best of 10 kept the same partition objective", which is unclear, and the default split showed no change, which made a poor saved example. Fixed: the wording is now "Best of 10 found the same objective", and the page opens on the first Iris split where the two arms differ.
- Components: no pills or badges; the one chart is a single series with a muted grid, mono tick labels and one highlight color. No change needed.
- Landing page and hero: the first screen is an asymmetric split, question and results on the left, the measured chart on the right, one primary action. No change needed.
- Visuals: the chart is the only visual. No change needed.
- Motion: only the user-started, finite split playback, which pauses on hidden tabs and is replaced by a static path under reduced motion. No change needed.
- Template look: the palette, serif text and table rules come from the paper's results-table page rather than a default dark template.

## Other QA findings fixed before the rerun

- The status line was visually hidden with a 1px box, which the squeezed-text check flagged; it now stays visible as a short muted line.
- Lighthouse layout shift (0.93 mobile, 0.80 desktop in the first run): the page content was hidden until data loaded. Claim sentences are now written into the HTML at build time, the chart reserves its height with a fixed viewBox and the evidence table is pre-rendered.
- Phone at 250% text overflowed by 3px; select and table minimum widths now cap at the container width.

## Rerun

QA rerun passed 39 of 39 checks (first run 34 of 39; its report is in qa/history/). The tablet screenshot at 200% text reads cleanly: one column, no clipped words, the table and chart inside their own scroll regions. Open item: the chart's set names and tick labels are SVG text and do not grow with the page text setting, so at 200% they are smaller than the body copy; the same values are in the select and the evidence table.
