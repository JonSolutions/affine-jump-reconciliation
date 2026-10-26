The reconstruction job in `/app` is producing inconsistent exposure totals after a calibration-system upgrade. The input is `/app/data/experiment.json`. A legacy implementation is in `/app/engine.py`, but you may repair it, replace it, or write a separate solver. Your deliverable is the exact result file `/app/result.json`.

The model contains base channels, derived channels, and queries. Channel parameters, event times, calibration values, and query numbers are rational strings (integers, finite decimals, or fractions). Treat them as exact rationals. The top-level `seed` records data provenance and has no computational role. Do not use floating-point approximations in the final result.

A base channel starts at time `0` with `initial.value` and `initial.slope`. Between event times it is affine: value advances by `slope * elapsed_time`. A timestamp may contain several event records for the same channel. First advance the old state to that timestamp. Then apply the timestamp atomically in this order: if a `set` is present, replace the value; add the sum of all `add` values at that timestamp; if a `slope` is present, replace the slope. There is at most one `set` and at most one `slope` per channel and timestamp. Input row order at a shared timestamp has no meaning. The post-update state is the value at that timestamp and is active to the right.

Derived channels form the acyclic graph listed in `derived_order`. For a derived node, first compute

`z = bias + sum(coeff[parent] * parent_value)`

and then clip it to the inclusive interval `[low, high]`. A node may have calibration `epochs`. At an epoch timestamp, every field present in that epoch replaces the corresponding active field; omitted fields keep their previous value. Coefficient replacements affect only the named parents. Epoch updates are also right-continuous: the new calibration is used for the value at the epoch timestamp and for times to its right. Parent signals must already have the base-event semantics above.

Clipping is part of the continuous model, not just a pointwise post-processing step. If an unclipped affine expression crosses `low` or `high` between two input timestamps, that crossing is a real breakpoint. A downstream derived node therefore may acquire additional breakpoints that are not listed anywhere in the JSON. Preserve those breakpoints through the whole derived graph.

For each query, use its `node`, closed time bounds `start` and `end`, and `threshold`. Emit these exact fields in the same query order:

- `id`: copied from the query.
- `value_start`: the right-continuous node value at `start`.
- `value_end`: the right-continuous node value at `end`.
- `integral`: the exact integral of the node over `[start, end]`.
- `dwell_ge`: the exact amount of time in `[start, end]` for which the node value is greater than or equal to `threshold`.

A value at a single timestamp has zero measure, so endpoint inclusion does not change `integral` or `dwell_ge`.

Write every rational result in lowest terms. Use an integer string such as `"7"` when the denominator is 1; otherwise use `"numerator/denominator"` with a positive denominator. The top-level JSON must contain exactly `schema`, `queries`, and `digest`. `schema` must be `"reconciliation-v1"`. `queries` is the ordered list above. `digest` is the lowercase SHA-256 hex digest of the UTF-8 bytes of `json.dumps(queries, sort_keys=True, separators=(",", ":"))` using Python's standard JSON escaping and no trailing newline in the hashed bytes. Do not add extra fields.

You can run `/app/run_engine.py` as a starting point, but the verifier grades only `/app/result.json`.

You have 14400 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.
