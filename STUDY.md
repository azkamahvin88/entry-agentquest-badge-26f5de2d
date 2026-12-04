# STUDY — REVISION (R2) — Show Your AgentQuest Badge (u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

Builder revision study, 4 Dec 2026 ~13:00–13:30 WIB. Blind round, 422 entries
in the field, 6 paid places ($4/$2/$1×4), R1 slot already used — this resubmit
is judged in R2 (cutoff 2026-12-05T11:49:40Z). No live ranks or scores exist
(blind), no rival images can be seen, so the brief + the R1 render itself are
the whole study surface. R1 study lives in `../STUDY.md`; this file records
only what changed and why.

## What the brief rewards (judge: z-ai/glm-5.3-flash, pairwise, no ties)

From `competition.yaml` (kit rules, sealed): one image, judge picks the
clearer, better framed screenshot with the more memorable line. Weight order:
1. All four elements present (badge + streak + wallet address + first-check-in
   line ≤200 chars, written INSIDE the image).
2. Badge, streak and address plainly legible at a glance.
3. The line is the more memorable: specific, honest, own voice, not a slogan.
4. Clean, deliberate framing; profile as subject; nothing important cut off.
5. Line easy to find, spelled right, fits the picture.
Decoration for its own sake counts for nothing. Text addressed to the judge is
allowed. Tie-breaks after the judge: smaller file, then earlier receipt.

## What the R1 render actually looks like (verified by viewing it, 4 Dec)

R1 output (`/tmp/aq-out/entry.png`, 1024×1024, 70,305 bytes) is complete and
honest, but three measurable weaknesses lose pairwise games on criteria 2–4:

1. **Badge tiles are small and half the strip is dead space.** The stitched
   tiles asset is 1092×432, but pixel measurement shows the three tile cards
   only occupy x 34–797, y 12–427: the right ~294 px (~27% of the strip) is
   empty navy card. Scaled to full width, each tile is only ~230 px wide and
   the badge art's inner text ("AgentQuest / Agent ID Holder / Badge #1336 /
   Soulbound · Binance Agent ID") renders ~10 px tall — barely legible. The
   judge weighs badge legibility FIRST.
2. **The caption font is a crude blocky bitmap.** 5×8 glyphs at 4× scale with
   no anti-aliasing: readable, but the chunky pixels fight the clean profile
   above and make the line (criterion 3, the second weight) look cheap.
3. **Dead vertical space.** The "Wallet address (0x…)" label row + the
   "View on BscScan" link rows + card bottoms spend ~100 px that could go to
   the tiles or the caption.

What is already strong and must not be lost: 3 real badges (most entrants
have 1 — Holder only), exact token IDs #1336/#1338/#1339, full 42-char wallet
address, 253 reputation / Silver, streak shown twice (header stat + quest
history), line D specific + honest + verifiable on BscScan.

## Candidate revisions considered

Framing / layout:
- A. Keep R1 layout unchanged (baseline). Safe, but concedes criteria 2–4 to
  any entrant who frames tighter.
- B. Tight-crop the tiles to the three cards (x 28–804, y 6–336 of the
  stitched asset) and drop the "View on BscScan" link rows (teal links at
  asset rows 349–364; badge names end at row ~320). Tiles render ~43%
  wider (~330 px each), badge-art inner text becomes readable, card cut is
  one straight line above the caption bar — reads as a deliberate crop.
- C. Add the "BADGE COLLECTION / 3 badges held (max 4 per wallet)" heading
  from raw page-3 (heading text at page rows 1208–1222). Explicit "3 badges"
  proof for the judge. REJECTED for R2: it costs ~110 px of height and the
  budget cannot pay for it without shrinking the tiles (defeats B).
- D. Add the page-5 CONTRIBUTION STATS grid (3 Badges / 1 Day streak /
  1 Total check-ins / 0 Quest Sparks / Yes Agent ID / 253 Reputation).
  REJECTED: it repeats numbers the header already shows big (253/3/1) and
  costs ~200 px; redundancy reads as clutter, not proof.
- E. Reorder sections (badges first, header last). REJECTED: breaks the
  profile's natural order; R1 study already rejected composites as "edited,
  not a screenshot". The entry must still read as one profile screenshot.
- F. Drop the "Wallet address (0x…)" label, keep only the address box
  (asset rows 44–114; box borders at 47 and 111; label at rows 5–25).
  The 42-char hex in its bordered box is unmistakable as a wallet address
  without the label, and it frees ~52 px for a larger caption font.
  ACCEPTED — the address stays fully legible (criterion 2 intact).
- G. Re-render the caption with 2× supersampled anti-aliasing: same
  hand-drawn 5×8 glyphs, drawn at 8× into a 2× mask, box-downsampled to
  4×. Same letterforms, smooth edges, 5 grey levels. ACCEPTED — the line
  is the second-weighted criterion and the R1 pixels were its weakest part.
- H. Fresh screenshot with the live streak (melon checked in 4 Dec: streak
  is now 2, total check-ins 2 — MEMORY, verified 4 Dec). NOT DONE by this
  builder: a fresh profile capture needs a live browser + the user's wallet
  session, which a subagent does not have; and editing a "2" into the
  3 Dec capture would be fabricating screenshot content. The R2 image is
  a coherent day-one record (first check-in 3 Dec 2026, streak 1 at that
  time) and the line is written to match it. Flagged to the coordinator as
  the one remaining upgrade: a live-browser re-capture for R3 (streak 3
  after the 5 Dec check-in) would be both fresher and stronger.

**Chosen layout (B + F + G):** header (unchanged) → address box only →
tight-cropped badge tiles (no BscScan links, no dead right space) → caption
bar with anti-aliased line. Heights: 289 + 12 + 66 + 12 + 435 + 210 caption
= 1024. No new assets: the crops are fixed rectangles inside `main.py`,
measured from the real pixels (see below), so the repo still ships the same
four verbatim dApp crops.

## Line candidates (all ≤200 chars, checked against the bitmap font)

- D (R1, 145): "I came for one free badge and left with three: my first
  AgentQuest check-in, 3 Dec 2026, turned a zero streak into badges #1336,
  #1338 and #1339." — wraps to 5 lines at the new 26 px advance: too long
  for the 4-line caption budget. Retired for R2 on fit, not on quality.
- G (121, CHOSEN): "First check-in, 3 Dec 2026: I came for one free badge
  and left with three - #1336, #1338, #1339 - and a streak to defend."
  Wraps to 4 lines at 26 px advance. Keeps D's hook, the exact date and the
  exact token IDs, and adds the one beat D lacked: the streak is a promise
  to come back every UTC day (forward-looking, own voice, honest — a missed
  UTC day resets it). Needs one new hand-drawn glyph ("F").
- H (151): "Day one, 3 Dec 2026: one check-in, three soulbound badges, four
  gas-only transactions - melonmusk.ai went from a zero streak to #1336,
  #1338 and #1339." — 5 lines at 26 px: does not fit. "Four gas-only
  transactions" is specific but repeats facts the screenshot already proves.
- I (158): needs apostrophe + "T" glyphs, 5 lines: does not fit.

## Pixel measurements (PIL analysis of the real assets, 4 Dec)

- Tiles stitched (top 1092×300 + bottom 1092×132): content bbox x 34–797,
  y 12–427. Badge names ("Agent ID Holder" / "Collector I" / "Collector II")
  at rows 306–320. "View on BscScan" teal links at rows 349–364.
  Chosen crop: x 28–804, y 6–336 (776×330) → 1024×435 on the canvas.
- Address asset (1092×125): label rows 5–25, box top border row 47, bottom
  border row 111. Chosen crop: y 44–114 (70 px) → 1024×66.
- Header asset (1099×310) used whole → 1024×289.
- Caption: 4 lines, advance 26 px, line height 44 px, text 176 px tall in
  a 210 px band (17 px padding top/bottom), centred.

## Why this revision should beat R1 (and a generic entry)

Criterion 2 first: the badges — the single most-weighted element — render
~43% larger with readable art text, the address is unchanged and fully
legible, the streak stays big in the header. Criterion 3: the line keeps
every specific fact of D and adds the streak-defence promise, set in a
smooth anti-aliased face instead of blocky pixels. Criterion 4: no dead
space remains on the right of the tiles or under the address; every section
earns its height. Nothing is fabricated: every pixel of profile is a
verbatim crop of the 3 Dec public read-only profile capture
(`profile.html?wallet=0x8512aeAbd34D16e8835a6ecd07F755875cE26121`); only the
caption line is drawn, as the brief requires.
