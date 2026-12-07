# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), `SKILL.md` passes and `references/signs.md`. Three screenshots were opened as images after the first QA run's layout failures were fixed, all rendered the way `toolkit/qa/qa.mjs` renders them (root font size set on `<html>`, full page): desktop at 1440 px, phone at 390 px with 250% text (first 2,400 px), and tablet at 768 px with 200% text (the inspection bench). The final QA run's screenshots in `qa/screenshots/` come from the build after the fixes below and were not opened again, to keep within three.

## Direction

- Product: a study page that lets a reader check one paper's MNIST result and our extension, then inspect real test images under each training rule.
- Character: exact, tallying, unhurried.
- World: an acceptance-sampling inspection bench, where a lot of 100 is accepted when at least 90 pass.
- Moments: the tally strips of the selected image and the ProbAcc(0.1) dot plot.
- Signature: the acceptance line at 90 of 100, on every tally strip and nowhere else.

## Audit, sign by sign

| Group | Sign found | Where | Fix |
|---|---|---|---|
| Type | Numbers in mixed formats: Hoefler Text set old-style figures, so "Seed 0" read like "Seed o" and "Seed 1" like a small capital, beside lining figures in Monaco ids | Bench seed radios, first-screen facts, claim text | `font-variant-numeric: lining-nums` on the body, `lining-nums tabular-nums` on tables |
| Type | Headings at weight 700: DIN Alternate is installed only as Bold | Every heading | Headings, labels and figures moved to Avenir Next Condensed at weight 500; registry entry re-claimed with the new pairing (accent unchanged) |
| Type | A long word broken mid-syllable without a hyphen ("Probabilist / ically") at 250% text on a phone | First-screen title | Soft hyphens in the title word; headings use `hyphens: auto` with `overflow-wrap: break-word` |
| Type | File names hyphenated as prose ("da-ta.json") | Status line, source pointers | `hyphens: manual` and `overflow-wrap: anywhere` on mono text |
| Layout | Page wider than the phone (642 px at 390 px, 1,604 px at 250% text), from grid columns sized to their widest content | Bench controls, first screen | Single columns set to `minmax(0, 1fr)`, `min-width: 0` on grid children, full-width select |
| Spacing | Title squeezed under 4 times its font size at 250% text | First-screen title on a phone | Phone title 1.75rem, page edge 0.75rem |

Checked and not found: hue gradients, gradient text, glows or coloured shadows, colour washes or blobs, emoji, icon sets, uppercase tracked labels, italic emphasis, exclamation marks, trailing periods on labels and buttons, hype words, pills, badges, a centred stacked hero, more than one primary action on the first screen, looping or entrance motion, stock imagery. The chart has one series per rule with distinct shapes as well as colours, a muted grid and mono axis labels.

## Checklist

- Direction written and followed: yes.
- Spacing on the 4 px scale in rem steps (4, 8, 12, 16, 20, 24, 32, 48), equal rows in the picker at 44 px: yes.
- One tinted neutral ramp, three text roles, one accent with contrast 5.26 on the page (light) and 8.33 (dark): yes.
- No emoji, no icon set needed: yes.
- Type at weight 500, no tracked uppercase, no italic, no negative tracking: yes after the fix.
- Numbers in one figure style with tabular figures in tables: yes after the fix.
- Radii: controls 8 px, sheets 12 px.
- First screen composed as a split (question and two facts beside one saved example), one primary action.
- Template check: the tally strips with the 90 line, the lot-inspection wording and the stamp violet belong to this study; swapping in another paper's name would leave a page about 100-copy tallies that no longer fits.

## Not verified

The fixed build was checked by the final QA run (overflow, narrow text, axe, Lighthouse) and by a numeric probe at 390 px, 768 px at 200% and 390 px at 250%, but its screenshots were not opened as images. No screen-reader session and no session with people were run.
