# Whole-tray coverage receipt

Independent offline prototype inspired by Hundred's automated visual-inspection workflow for incoming precision parts. Hundred already describes scanning individual parts in shipping trays and retaining images per part. This experiment explores a reviewable evidence receipt for a fictional tray manifest, not an assertion of a missing feature or a test of Hundred's product.

## Run

Python 3.9+ standard library; no external dependencies, image processing, devices, services or integrations.

```sh
python -m unittest -v
python main.py demo.json
```

Exit 0: READY (all expected slots have consistent PASS evidence and no unknown slot); 1: HOLD (valid data but incomplete, conflicting or failed evidence); 2: INVALID (malformed data or ambiguous manifest).

Each nonempty manifest declares tray ID, scan ID, cosmetic spec revision and unique expected slot and part IDs. Observations bind the same identifiers, photo reference, and PASS/FAIL. Exact duplicates do not count twice; unidentified/stale observations hold affected slots, unexpected slots hold the tray, and references reused across current slots hold those slots. Multiple matching observations with distinct refs may be legitimate, but any conflicting FAIL holds the slot. Input identities must be nonblank, exact strings. Repeated JSON keys, ambiguous expected IDs, malformed observations and unsupported verdicts are invalid.

## Example

Fictional non-safety-critical consumer hardware clips in six tray slots. Six submitted observation rows all say PASS, including a duplicate row, but only two slots have matching unambiguous evidence:

- Slot 1, slot 6: verified PASS evidence.
- Slot 2: observation refers to the previous cosmetic revision.
- Slot 3: missing observation.
- Slots 4, 5: reuse the same photo reference despite distinct physical positions.

Output: 2/6 verified pass, 4 held, 1 exact repeat ignored, overall HOLD (exit 1). “Verified” refers to consistency of supplied synthetic metadata only. No photos, ground-truth measurements or model were used. This cannot assess image authenticity, visual quality, actual defects, traceability in a live system, or real-world suitability for release. Any physical inspection and release require actual validated evidence and appropriate procedures.

## Public research checked Dec. 25, 2026

- [Hundred official site](https://hundred.systems/): whole-tray inspection, per-part images, cosmetic specifications, and quarantine guidance.
- [Launch YC](https://www.ycombinator.com/launches/WhN-hundred-automated-inspection-for-precision-hardware-parts): founder launch (about two months prior), high-volume whole-tray imaging.
- [YC company profile](https://www.ycombinator.com/companies/hundred): F26, three-person San Francisco team.
- [YC Jobs](https://www.ycombinator.com/companies/hundred/jobs): zero YC listings; no student internship verified.
