## Difficulty

The task combines exact rational event propagation with a clipped derived-channel DAG. Simultaneous base updates and calibration changes use right-continuous semantics, while saturation can create breakpoints that are not present in the input timeline and then propagate into downstream nodes.

## Reference solution

The reference builds exact piecewise-affine segments, refines them at every relevant parent/calibration breakpoint, inserts interior clipping crossings, then evaluates the requested point values, integrals, and dwell durations.

## Verification

The verifier does not execute submitted code. It validates only `/app/result.json` against sealed exact ground truth generated independently from the synthetic case. The expected result is absent from the agent environment.
