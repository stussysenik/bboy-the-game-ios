# Open Questions — unresolved branches of the design tree

Carried over from the 2026-07-05 grill session. Each needs an answer before
its phase starts; none block Phase 0.

## Capture & input (blocks Phase 1)
1. **Single fixed camera, handheld phone, or multi-camera?** Recommendation:
   design for one fixed iPhone on a tripod at 240fps first (cypher-side
   realism), treat multi-cam fusion as a later accuracy upgrade. Handheld
   crowd footage is the hardest input — don't gate the MVP on it.
2. **Live vs. replay?** Recommendation: replay-first (judge reviews the run
   seconds after it ends, like gymnastics). True live overlay is a Phase 2
   stretch, not a Phase 1 requirement.

## Measurement (blocks Phase 1 validation)
3. **What is ground truth?** Who hand-labels rev counts and hold times, and
   how do we resolve labeler disagreement? Recommendation: 240fps slo-mo +
   two independent labelers + adjudication; publish inter-labeler agreement.
4. **Uncertainty presentation:** does the overlay show "3 revs" or
   "3 revs ±0"? Recommendation: show confidence; suppress output below a
   confidence floor rather than guessing (a wrong number on broadcast is
   fatal to credibility).

## Rubric (blocks Phase 3)
5. **Who authors Code of Points v0 weights?** Solo draft, or recruit 2–3
   respected judges/OG bboys as co-authors? Recommendation: recruit —
   community legitimacy is the product's adoption currency, and co-authors
   become your WDSF ambassadors.
6. **Variety/repetition scoring:** within one round, one battle, or across a
   whole event? Affects data model early.

## Pitch & business (blocks pitch assembly)
7. **Red Bull first or WDSF first?** Recommendation: Red Bull first — they buy
   broadcast innovation on a demo; WDSF moves at governance speed and will be
   easier to approach with "as seen at BC One" leverage.
8. **What's the ask?** Pilot at one event? Funding? Data access (archive
   footage for training)? Recommendation: ask for archive footage + a pilot
   slot; the footage is worth more than money at this stage.

## Game surface (blocks Phase 5 — park until pitch done)
9. Game genre call: camera-scored training app vs. full game with
   progression/battles. Park it.
10. Does the game need character animation (expensive) or is it
    overlay-on-your-own-video (cheap, novel)? Park it.
