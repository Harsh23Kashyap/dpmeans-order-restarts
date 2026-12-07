# UI spec

## Audience and job

A clustering researcher, possibly the paper's author, with five minutes. They should leave knowing what the paper claimed in Table 1, how close our repeat came, what the point-order restart test found, and that every number traces to a saved run. The application lets them pick one of the 160 saved units (a UCI set and one split), read its NMI, objective and cluster count for both arms, compare it to the set mean and to one-init k-means, and export the unit with provenance.

## Direction from the research object

The paper's evidence is a printed results table: rows of UCI sets, columns of NMI. Our extension is a paired difference per set. So the page reads like a results table page from a proceedings volume: warm paper ground, serif text, figures in a monospace column, hairline rules between rows, no cards. The one rich element is the paired-difference strip: eight rows, one dot each, against a shaded band for the preregistered tie margin. Everything else stays quiet.

## Type pairing

- Headings and body: Iowan Old Style, falling back to Charter, Georgia, serif. Weights 400 and 600 only.
- Labels and controls: Gill Sans, falling back to Seravek, system sans. Sentence case, no tracking.
- Figures: Menlo, ui-monospace, with tabular numerals, so NMI columns align.

## Palette with contrast

Light: ground #f7f5ef, panel #ebe8df, text #1d2226 (14.71:1), muted #4a535a (7.2:1), accent #b8091b (6.23:1 as text). Dark: ground #14191c, panel #1f262a, text #e8e6e0 (14.19:1), muted #a9b1b6 (8.14:1), accent #f08a8f (7.37:1). Chart lines #6b757c light and #87929a dark, both above 3:1. All pairs are in palette.json and pass `prt contrast`. The accent marks only the selected set in the strip, links and the primary button.

## Spacing

4px base, steps 4, 8, 12, 16, 24, 32, 48, 64. Measure capped at 68ch for prose. Section gaps 48px, gaps inside a section 12 to 16px.

## Layout archetype

First screen is a split: left column holds the question, what the paper showed, our finding with its denominator and the control result; right column holds the strip chart, which doubles as the saved example (Iris is preselected because it moved most). Below, one application section, then disclosures for the paper, our repeat, the extension, methods and limits, evidence, sources and licences. At narrow widths and at 200% text the split stacks.

## Signature visualisation

Eight-row strip, one row per UCI set, x axis is best-of-10 minus single-order NMI. A shaded band covers minus 0.01 to plus 0.01, the sealed tie margin. Each dot is the per-set mean from the sealed analysis (C4). A thin bar at the top shows the overall estimate with its 95% interval (C1). Clicking a row selects that set in the application.

## Control states

Set picker: a native select. Split picker: a native select of the 20 split seeds. Buttons: default (accent fill), hover (darker fill), focus (3px ring), disabled (muted, not used). Retry button on load failure. Export button writes a JSON file.

## Motion

One finite, user-started playback: "Step through splits" walks the 20 splits of the chosen set once, 600 ms apart, with Pause. It stops on hidden tabs and is replaced by a jump to the last split under reduced motion. No other animation.

## Copy tone

Plain and specific, numbers with denominators, labels of evidence next to each result (actual local execution, clean rerun, separately implemented local validation). The differing Table 1 count sits in the repeat section and is framed as a difference in setup, not on the first screen as a headline.

## Numbers

Static numbers come from claims.json display values. The application shows per-unit values projected from results/extension-a1/extension.json, which passed the independent validation (amendment-2-validation.json); build/check_projection.py compares every projected field back.

## References used

1. Kulis and Jordan, ICML 2012, Table 1: the row-per-set layout and the NMI figure column.
2. Unslop by Damir Sokolovsky (CC BY 4.0), signs list: quiet chrome, one accent used once or twice, no pills, sentence case labels.
3. The dataviz method in the local skill set: one series, muted grid, mono labels, one highlight colour for the selected row.
4. Printed proceedings pages: hairline table rules instead of boxed cards, which decided the no-card layout.
