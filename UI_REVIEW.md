# Attribute Gate interface review

Reviewed locally in the native in-app browser on 13 December 2026. These are observed checks, not a claim of accessibility conformance.

## Observed

- All 192 saved slots rendered with source text; all three policies were selected for each, covering 576 views.
- Module and outcome filters, a one-item gain view, a zero-item view, previous/next controls and policy selection were exercised.
- The empty view initially left the previous review action enabled. It now clears the data and disables review actions. The repaired state was checked.
- Save persisted the note; Cancel and Escape discarded editor changes. An actual downloaded export matched its compressed source record, including all three outcomes and the saved personal note.
- A real missing case file produced HTTP 404, explicit unavailability and a disabled review action. Restoring the file and using Retry recovered the evidence. No missing file remains.
- 390px and 320px layouts were inspected. A ranking-panel grid overflow was fixed with a zero minimum width; document width then equalled viewport width at both sizes with the larger-text control active. The 320px dark review dialog remained usable. This was not a browser 200% zoom test.
- The diagram now switches to a legible vertical layout below 600px. The phone view and desktop diagram were inspected. Playback reaches step four and stops; pause and manual stepping work. Play scrolls the diagram into view; offscreen, hidden-document and reduced-motion stop branches exist.
- Keyboard activation of the skip link focused the annotation bench. Native modal focus and Escape were checked. A full spoken screen-reader session was not performed.
- Actual function code, the raw diagnostic disclosure, the three-arm outcome disclosure and the paired-result figure were inspected.
- Private axe-core 4.10 check: zero automatic violations and 48 rule passes in both light and dark default loaded views. Manual incompletes remain: aria-prohibited-attr (one node) and color-contrast (13 nodes). The first dark check found six contrast failures during interpolated button backgrounds. Removing the background transition resolved them; the zero-violation rerun is the current result. The iframe locator click failed once; native AX interaction was used to reach the theme control.
- Console-error read returned no entries in the checked application tab after recovery.

## Boundaries

The site replays the first frozen study. It neither infers a new annotation nor edits a source project. Reviewer notes are personal judgments and do not alter research results. A no-new-error annotation may contain Any or coexist with existing errors. Those limits are visible beside the outcome.

OS-level reduced-motion emulation, full 200% browser zoom, spoken-reader navigation, comprehensive SVG contrast and user testing remain unverified. Static reduced-motion branches are not recorded as a successful native OS preference test. The first official performance request is recorded separately after deployment; no performance score is assumed here.

Project design choices: code/evidence review bench, restrained blue selection, readable Palatino/Verdana contrast, native controls with explicit labels, concise result first, details on demand. No development credits or generic promotional claims are included. Full research attribution remains in NOTICE.md.
