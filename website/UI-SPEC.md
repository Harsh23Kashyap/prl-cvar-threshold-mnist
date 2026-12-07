# UI spec: probabilistically robust learning, checked on 2,000 MNIST test images

Written before the page code. Every number on the page comes from `claims.json` (rendered from `data.json`, which `build/project_data.py` builds from validated results). Per-image tallies in the inspection bench come from `results/extension/*.json` (`metrics.correct_counts` and `metrics.clean_correct`) and `build/check_projection.py` compares each one back.

## Audience and job

A reader who knows machine learning, often one of the paper's authors or a student in the area, with five minutes. Their job: see what the paper set out to show, how close a small CPU reproduction came, what our threshold extension measured and under which setup, and then open one real test image and check its tallies themselves. The page never asks them to trust a summary they cannot inspect.

## Direction

- Product: a study page that lets a reader check one paper's MNIST result and our extension, then inspect real test images under each training rule.
- Character: exact, tallying, unhurried.
- World: an acceptance-sampling inspection bench. A lot of 100 items is inspected and accepted when at least 90 pass; ProbAcc(0.1) is the same rule applied to 100 perturbed copies of one image. Tally sheets, lot tags, a stamp pad with violet ink.
- Moments: the tally strips of the selected image, and the one measured chart of ProbAcc(0.1) per seed.
- Signature: the acceptance line at 90 of 100, drawn on every tally strip and nowhere else.

## Type pairing

- Avenir Next Condensed at weight 500 for headings, labels, control text and figures: inspection forms set field names and counts in a narrow plain sans, and the condensed width keeps long words such as "Probabilistically" inside a phone at 250% text. DIN Alternate was the first choice, but its only installed face is Bold, which breaks the 400 to 500 weight rule, so it was replaced after the screenshot review.
- Hoefler Text for running text, set with lining figures so counts read the same in prose and in labels.
- Monaco for MNIST test-image ids and file pointers.
- Fallbacks: `"Arial Narrow", Arial, sans-serif`, `Georgia, serif`, `ui-monospace, monospace`.
- Scale in rem so it follows the root size: 0.875, 1, 1.125 (body), 1.25, 1.5625, 2.5. Figures use `tabular-nums`. Sentence case everywhere, no tracked uppercase labels, no italic for emphasis.

## Palette and contrast

Neutrals are a cool grey ramp tinted a little toward the violet of stamp ink; the accent is a faded stamp violet, `#6d5f87`, claimed in the design registry (CIEDE2000 at least 15 from the accents it is compared with). Measured by `python3 -m prt contrast website/palette.json`:

| Pair | Light | Dark |
|---|---|---|
| Primary text on page | `#1f1d26` on `#f4f4f6`, 15.15 | `#ecebf1` on `#16151a`, 15.32 |
| Secondary text on sheet | `#4a4655` on `#ffffff`, 9.14 | `#c3c0cc` on `#1e1d24`, 9.34 |
| Muted text on page | `#5c5867` on `#f4f4f6`, 6.27 | `#a7a3b2` on `#16151a`, 7.37 |
| Accent text on page | `#6d5f87` on `#f4f4f6`, 5.26 | `#b6a9d6` on `#16151a`, 8.33 |
| Button label on accent | `#ffffff` on `#6d5f87`, 5.77 | `#16151a` on `#b6a9d6`, 8.33 |
| Released cell on empty cell | `#1f1d26` on `#e3e2e8`, 12.92 | `#ecebf1` on `#34323d`, 10.61 |
| Quantile cell on empty cell | `#6d5f87` on `#e3e2e8`, 4.48 | `#b6a9d6` on `#34323d`, 5.77 |
| ERM cell on empty cell | `#6b6777` on `#e3e2e8`, 4.26 | `#9a96a6` on `#34323d`, 4.36 |

All 36 declared pairs pass (text 4.5, line and control 3.0). Colour roles: the released rule is ink, the exact quantile is the accent, ERM is a grey step. The accent also marks the selected image and the primary action; nothing else is coloured.

## Spacing

4px grid. Steps used: 4, 8, 12, 16, 24, 32, 48, 64 (as rem). Inside a group 8 to 16, between groups 32 to 48, page edge 24 (phone 16). Controls at least 44px tall. Radii: controls 8, sheets 12, nothing is a pill.

## Layout archetype

Lot inspection split. First screen: on the left the question, what the paper showed (with its setting) and our reproduction of the paper's ordering (with its setting and denominator), with one action; on the right one saved test image drawn as two tally strips, ERM against the released rule at seed 0. Then sections, each heading naming its own setting: the paper, our reproduction, our extension, the inspection bench, then disclosures for methods and limits, evidence and checks, sources and licenses. Text column capped near 70ch; the bench uses the full width up to 72rem.

Because `LOCAL_STATUS.json` marks the extension result as sensitive, the first screen leads with the question and the paper, and the extension result sits in its own section, framed as a difference in setup (the released code's threshold rule against an exact quantile).

## Signature visualisation

Tally strip: one row of 100 cells for one image under one trained model. Filled cells show how many of the 100 random perturbations (uniform in the l-infinity ball of radius 0.3) were classified correctly; the filled cells are a count, not the order of the perturbations, and the caption says so. A vertical rule at 90 is the acceptance line: an image at or above it is counted by ProbAcc(0.1). Each strip has a text label with the count and the verdict, so colour never carries meaning alone, and an `aria-label` with the same sentence.

The one measured chart is a dot plot of ProbAcc(0.1) per training seed for the released rule and the exact quantile, with ERM at seed 0, values from claim C3, with the same numbers in a table beside it.

## Control states

- Image picker: native radio buttons in four labelled groups; hover darkens the row, checked rows get the selected-row surface and the accent text, focus shows a 3px accent outline.
- Comparison select and seed radios: native controls with a visible border; the seed radios are disabled with a reason when the comparison involves ERM, which has seed 0 only.
- Primary action (download case record): accent fill with white label; hover one step darker; focus outline offset 2px; after a download a status line names the file.
- Loading: the status line has `aria-busy="true"` and says what is loading. Error: an explained message and a Retry button. Storage denied or corrupt: the page runs with default choices.

## Motion

One user-started playback, "Step through the images", that moves the selection through the listed images once (finite), with Pause, and stops when the tab is hidden. Under reduced motion the button is hidden and the evidence table already lists every run. Transitions only on colour and background, 120 ms ease-out. No entrance animation.

## Copy tone

Plain and specific, numbers with denominators, each claim under a heading that names its setting. No hype, no exclamation marks, no trailing periods on labels and buttons, no em or en dashes. Differences from the paper are written as differences in setup and scale.

## References used

1. The paper's definition of ProbAcc (equation 6.1, arXiv 2202.01136v3) and its Table 3: decided the signature, the 90-of-100 acceptance line, and the first-screen paper result.
2. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md: decided the direction lines, quiet chrome with one accent, weights and sentence case, and the screenshot review recorded in UNSLOP_REVIEW.md.
3. The /ui skill's typography and spacing rules and its list of AI-default looks: decided the rem type scale, the 4px steps, and avoiding the cream, serif and terracotta look.
4. The toolkit's site starter `base.css`: decided the stacking layouts (`.stack-grid`, `.pair-list`, named scroll regions) that keep text readable at 200% and 250%.
