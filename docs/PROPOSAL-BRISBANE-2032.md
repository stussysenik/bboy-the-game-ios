# Proposal — The Road to Brisbane 2032

**Objective instrumentation for Olympic breaking, built backward from July 2032.**
*July 2026 · companion to `VISION.md` (what/why) and `PLAN.md` (how). This
document is the when.*

---

## 1. The window is open right now

Three dates define everything:

- **2026 (this year):** the IOC Session decides Brisbane 2032's initial sports
  programme. WDSF and DanceSport Australia filed the formal expression of
  interest for breaking in June 2025. The decision is live.
- **Nov 12–13, 2026:** breaking competes at the Dakar Youth Olympic Games —
  the entire breaking establishment (WDSF officials, judges, federation
  delegates, broadcast partners) in one room, four months from now.
- **July 2032:** Brisbane. Breaking's shot at returning to the adult Olympics
  after being cut from LA 2028.

Breaking was dropped from LA 2028 largely on a *credibility* problem: judging
perceived as subjective and unserious. That is precisely the problem this
engine exists to solve. We are not spectators to the 2026 decision — a working
demonstration that breaking's technical axis can be measured and scored
reproducibly is the strongest single argument for reinstatement. Gymnastics,
diving, and figure skating survived their judging scandals by adopting a Code
of Points and instrumentation. Breaking gets both, from us.

## 2. What gets built (one paragraph)

One Swift-native engine, two layers: **Layer 1 Measurement** — CV +
biomechanics turning battle video into physical quantities with uncertainty
bounds (revolution counts, airtime, freeze stillness, BPM phase-lock); same
input, same numbers, every time. **Layer 2 Rubric** — an open, versioned
**Code of Points for breaking**: published difficulty values and defined
execution deductions, applied identically to everyone. Musicality and artistry
stay human. Surfaces: a broadcast overlay app (the pitch), later a consumer
game, and a private research lab feeding the models. Full detail in
`VISION.md`; phase mechanics in `PLAN.md`.

## 3. The six-year timeline, backward from Brisbane

### 2026 H2 — Build and be in the room (the sprint that matters most)

| Dates | Phase | Deliverable |
|---|---|---|
| Jul 6 – Jul 12 | **Phase 0** — Taxonomy & Rubric v0 | ~30 moves, difficulty + deduction tables. Pitchable to WDSF as a governance artifact on its own. |
| Jul 13 – Aug 9 | **Phase 1** — Measurement MVP (**go/no-go gate**) | Windmill rev count, airflare revs + airtime, freeze stillness — validated against hand-labeled 240fps footage, ≥95% rev exact-match, honest error bars. |
| Aug 10 – Sep 6 | **Phase 2** — Broadcast overlay | 90-second demo video + TestFlight build. The "Hawk-Eye for breaking" asset. |
| Sep 7 – Oct 4 | **Phase 3** — Rubric engine | Full battle scored end-to-end; bit-identical reproducibility; audit trail citing rubric + model versions. |
| Oct – Nov 13 | **Pitch window** | Package (demo video, TestFlight, one-pager, CoP v0, accuracy report) in front of Red Bull BC One and WDSF contacts, timed to Dakar's breaking finals Nov 12–13. |

Phase 1 is the only genuinely risky phase — pose estimators fail on inverted,
fast bodies, which is why it's front-loaded and gated. Phase 4 (private
reference lab: mocap mining for synthetic training data) runs in parallel all
year and never ships.

### 2027 — Prove it in the wild
Deploy at real events: shadow-score the Red Bull BC One cycle and WDSF
competitions, publishing engine-vs-judge agreement statistics openly. Ship the
**Tier 3 breaking-specific fine-tuned pose model** (the moat) trained on 2026–27
captured footage plus lab-derived synthetic data. Code of Points v1 revised
with community input.

### 2028–2029 — Institutionalize
WDSF pilot: sanctioned use as a judge-assist instrument (replay + technical
numbers, humans decide) at World Championships. If breaking missed the 2026
initial programme, this is the ammunition for the additional-sports window
(LA28's extras were confirmed ~5 years out; Brisbane's would land here) — the
pitch becomes *"the judging problem is solved, demonstrably."* CoP v2 drafted
as the Olympic-cycle standard.

### 2030–2031 — Lock and certify
Gymnastics-style: rubric and model versions **frozen for the Olympic cycle**.
Certification runs, judge training, broadcast-integration builds with the host
broadcaster, live deployment at Brisbane test events (2031).

### 2032 — Brisbane
Two seats at the Games, either sufficient alone: **broadcast** — the live
overlay as the TV replay product (the Hawk-Eye seat, commercially viable even
if scoring stays fully human), and **sport** — official technical-scoring
instrumentation under the WDSF-adopted Code of Points.

## 4. Honest risk ledger

1. **Inverted-pose tracking fails** (the load-bearing risk) → Phase 1 gates in
   4 weeks; mitigations are 240fps capture, temporal models, and the fine-tune.
   Even a failed gate leaves CoP v0 — still a pitchable standard.
2. **Breaking doesn't make Brisbane** → the engine's value is Olympic-
   independent: Red Bull BC One is annual, WDSF championships run regardless,
   and the game surface (Phase 5) is a consumer business. The Olympics is the
   ceiling, not the floor.
3. **Incumbent inertia** (judges, federations) → posture is judge-*assist*,
   never judge-replacement; the rubric is open and community-auditable; error
   bars published from day one. Trust is the product.
4. **Legal** → hard lines already drawn: nothing from the reference lab is
   ever distributed; everything public is clean-room; athlete video processed
   on-device by consent.

## 5. What success requires this quarter

Believe-and-build, concretely: **13 weeks of focused execution (July 6 –
October 4, 2026)** producing the four pitch assets, then physically or
digitally in front of WDSF and Red Bull before the Dakar finals. Everything
after 2026 is relationship-building and engineering on a proven core. The
six-year runway to Brisbane is real — but it is earned or lost in the next
four months.
