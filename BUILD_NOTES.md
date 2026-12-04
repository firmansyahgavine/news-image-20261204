# Build notes — "Sum up 4 December's world news in one image"

## Concept (2 lines)

A newspaper front page for a single day, drawn procedurally: masthead
"THE WORLD TODAY — FRIDAY · 4 DECEMBER 2026", one lead story, three
story panels with hand-drawn icons, and a red ticker of the day's other
headlines. `main.py` (pure Python 3 stdlib) rasterises shapes and a
hand-made 5×7 bitmap font onto a 2× supersampled canvas, downsamples,
and writes one deterministic PNG to the output directory.

## The day's news — what was picked, and from where

Researched on 2026-12-04 (WIB morning) and cross-checked across at
least two independent sources per story before anything was drawn.

**Lead — the strongest El Niño on record.** The WMO's El Niño/La Niña
Update (Geneva, Thu 3 Dec): the current event is the strongest since
modern records began in 1950, "literally off our monitoring charts"
(Secretary-General Celeste Saulo); central Pacific sea-surface
temperatures are forecast to average 3.7 °C above normal for
December–February (vs a 2.6 °C peak in 2015-16), peaking in
December–January with a near-100% probability of persisting through
March; the WFP warns 49 million more people could be pushed into acute
food insecurity by the end of 2027; António Guterres called it "a
planetary pressure cooker". Sources: UN media (UNifeed), Reuters via
WNCY, SciMex/WMO release, Wikipedia's event summary.
Icon: a globe in heat-halo rings with a thermometer riding high.

**Panel 1 — can an AI share a $1M prize?** The Clay Mathematics
Institute is undecided on its $1M Millennium Prize after Levent
Alpöge's Claude-assisted, Lean-checked proof of the Riemann Hypothesis
(announced 20 Nov, certified by the Lean community 21 Nov); Clay's
rules — qualifying publication, a two-year wait, general acceptance —
were written in a pre-AI era, and president Martin Bridson discussed
the dilemma in a BBC interview published 2 Dec. Sources: WinBuzzer
(2 Dec), Effortless Math's prize explainer (rules checked against
Clay's site), CiVL, AI Weekly.
Icon: the critical line Re = 1/2 with its zeros sitting on it.

**Panel 2 — India passes women's reservation bills.** Both Houses of
Parliament passed the Constitution (132nd Amendment) Bill, 2026 and
the Delimitation Bill, 2026 in a special session, clearing the way to
reserve seats for women in legislative bodies; the Rajya Sabha then
adjourned sine die. Sources: Jagran Josh and The Daily Jagran headline
digests of 4 Dec 2026.
Icon: a domed parliament house.

**Panel 3 — Russia summons French and British ambassadors.** Moscow
called in both ambassadors on 3 Dec after a purported transcript of a
phone call between French President Emmanuel Macron and the British
side circulated; the document is treated as a fabrication. Sources:
News-World EU Issue roundup of 4 Dec 2026 (event of 3 Dec).
Icon: the French and Russian flags with a rupture mark between them.

**Ticker.** Gukesh draws game 7 against Sindarov at the World Chess
Championship in Geneva (Jagran Josh); Nepal's August-flood death toll
reaches 5,366 (The Daily Jagran, disaster authority); a magnitude 5.5
earthquake in Turkey's Çorum province (Jagran Josh, AFAD); the UN
seeks $2.8 billion to fight hunger in the Horn of Africa (Jagran
Josh); Vodafone secures EUR 433M of EU/EIB funding for African mobile
and broadband expansion (News-World, 4 Dec).

## Determinism

No randomness, no clocks, no network, no files read. Two runs —
including one under `python3 -P -s` — produce byte-identical PNGs
(sha256 e18411e7…, 30,385 bytes, well under the 1 MiB cap).

## Revision history

First render had two layout faults, both caught by eyeballing the
output: the masthead title (u=11) collided with the dateline row, and
the ticker wrapped onto a third line that fell outside the red band.
Fixed by setting the title to u=10 and re-flowing the ticker (shorter
copy, tighter line step) — the PNG above is the corrected render.
