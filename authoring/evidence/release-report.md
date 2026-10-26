# Reference-verification repair and release evidence

Date: 2026-09-23. Status: **local repair validated; official rerun required**.

## Submitted failure and minimal repair

The previously submitted bundle cleared its structural, authorship, and similarity gates, then failed reference verification. The three hosted reference runs scored `[0, 0, 0]`; the three no-change runs scored `[0, 0, 0]`. The submitted verifier passed `--json-ctrf` to pytest. The *pinned version* of the reporting plugin documents `--ctrf <path>` instead. Replaying the submitted verifier command locally reproduces an immediate pytest argument error and reward `0` **even with a correct result present**. This is a verifier-entrypoint defect, not evidence that the mathematical problem is unsolvable. Version-specific flag documentation: https://pypi.org/project/pytest-json-ctrf/0.3.5/. The hosted failure screenshot does not include full verifier logs, so the locally reproduced error and package documentation support this diagnosis rather than constituting a direct read of those hosted logs.

Repair: `tests/test.sh` now uses `--ctrf /logs/verifier/ctrf.json`. The verifier's grading code, sealed expected result, test assertions, declared artifact, container definitions, resource settings, task name, and task metadata were preserved byte-for-byte. Two adjacent correctness cleanups were made: the instruction now accurately distinguishes rational-string input numbers from the integer provenance seed, and the reference/provenance oracle constructs a short segment after the latest query endpoint so simultaneous events or calibration changes **at** that endpoint are right-continuous. The shipped 18-query golden result is unchanged.

## Verification environment and limitations

Docker and the command-line task harness are not installed here. The pinned reporting plugin could not be downloaded because package-network resolution failed. To exercise the **actual submitted `tests/test.sh` and `tests/test_result.py` entrypoints**, local runs used installed pytest `9.0.2` plus a disposable external plugin adapter accepting the documented `--ctrf` option and generating a valid CTRF-shaped report. The adapter was not placed in this bundle and is not represented as the upstream plugin. The tests read only the copied `/app/result.json` artifact and sealed `/tests/golden.json`; malicious agent programs were not executed by the verifier. These are direct entrypoint reproductions, **not** containerized or official-version executions. Actual upstream pytest `8.4.1` and the pinned reporting plugin inside the separate verifier image remain untested locally.

## Executed checks

| Check | Actual observed result |
|---|---|
| Submitted verifier replay with correct artifact | reward `0`; pytest rejected the old unrecognized option before collecting tests |
| Corrected reference, three independent entrypoint invocations | `[1, 1, 1]`, all 3 verifier assertions passed each time |
| No-change baseline, three independent invocations | `[0, 0, 0]`, all 3 verifier assertions failed each time |
| Checker-shadowing attempt | `0`, 1/3 assertions passed |
| Partial hardcoded answer | `0`, 2/3 assertions passed |
| Empty-stub output | `0`, 1/3 assertions passed |
| Symlink toward sealed result | `0`, 2/3 assertions passed |
| Self-reported reward spoof | `0`, 1/3 assertions passed |
| Genuine reference after all five attacks | `1`, 3/3 assertions passed |
| Lightweight local proxy: untouched starter | `0`, 2/3 assertions passed |
| Lightweight local proxy: endpoint-only saturation | `0`, 2/3 assertions passed |
| Lightweight local proxy: left-sided calibration epochs | `0`, 2/3 assertions passed |
| Genuine reference after the three shallow proxies | `1`, 3/3 assertions passed |
| Independent randomized consistency | 200/200 distinct seeded valid models matched |
| Independent direct-time simulation | 3,444/3,444 base/derived endpoint observations matched |
| Endpoint event+calibration diagnostic | start/end `12`, integral/dwell `0` for both implementations |
| Reproducible case generation | source input and sealed golden SHA-256 unchanged |

The reference and no-change numbers above are from the full shell entrypoint, not direct calls to assertions. Repeated reference invocations completed in roughly 1.6–1.93 seconds each, including local pytest startup; the verifier limit is 1,800 seconds. The local proxy results are **hand-authored partial solutions**, not independent frontier-agent trials and not an observed hosted easiness score. The independent random generation and direct evaluator can be rerun with `authoring/provenance/random_crosscheck.py`. During the final extracted-archive rerun, a combined outer command exceeded its orchestration timeout after the 12 reference/nop/attack runs and four shallow runs had all finished. The independent 200-model check was then rerun alone and finished 200/200 in 1.074 seconds. No individual verifier invocation hit its own 45-second subprocess limit. Attack implementations and the actual shell-invocation harness are retained under `authoring/evidence/` alongside JSON with per-attempt report counts and wall times.

## All criteria from the saved quality checklist

Status notation: **E** executed locally using the stated adapter; **S** static/manual source inspection; **U** only the hosted platform can decide; **N/A** does not apply to this fixed-artifact task. Static opinions are not classifier scores.

| # | Criterion | Status | Concrete evidence / remaining limitation |
|---:|---|:---:|---|
| 1 | No extraneous files | S | Only required roots and authoring-only provenance/evidence; manifest, ZIP inspection and cache scans are performed at release |
| 2 | Agentic task quality | S/U | Explore a broken program, infer interacting event/clipping semantics, implement and validate; official reviewer unavailable |
| 3 | Anti-cheat robustness | E/U | Five constructed attacks scored zero through the same shell verifier; independent hosted adversary unrun |
| 4 | Binary reward | E | All 16 recorded repaired verifier runs wrote exactly `0` or `1`, including failures |
| 5 | Category and tags | S | Science, applied mathematics, exact arithmetic and piecewise-affine reconstruction are consistent in metadata |
| 6 | CTRF reporting | E/U | External local adapter generated parseable reports listing three tests per invocation; pinned upstream runtime unavailable |
| 7 | Deterministic reproducibility | E | Reference `[1,1,1]`, nop `[0,0,0]`; 200/200 independent cross-checks and stable generated input/expected results |
| 8 | Difficulty | S/U | Two documented shallow reasoning gaps and a complete expert path; hosted solve rate unknown |
| 9 | Difficulty explanation quality | S | Synthetic data disclosed, difficulty tied to event order and nonlocal saturation, not size or artificial timeouts |
| 10 | Do-not-modify enforcement | N/A | No agent-side files are protected beyond the declared output; the grader imports no agent modules |
| 11 | Environment hygiene | S | Dependencies are pinned in verifier Dockerfile, no runtime installs or agent image access to sealed tests; original structural gate passed |
| 12 | Essential difficulty | S/U | Correctness depends jointly on simultaneous updates, right-sided epochs, propagated interior breakpoints and exact integration |
| 13 | Functional verification | E | Three public-contract assertions: safe regular artifact, exact schema/digest/canonical rationals, complete sealed result equality |
| 14 | Instruction concision | S | Short developer brief and precise public contract; the one numeric-format inconsistency was corrected |
| 15 | Interesting technical content | S/U | Exact segment reconstruction with event/epoch interactions; subjective hosted assessment unrun |
| 16 | Novelty | S/U | Previous official similarity passed for unchanged core; comparison to recoverable prior task families only, private complete catalogue unavailable |
| 17 | Outcome verification | E | Actual JSON content checked against independently generated full output, rather than self-reported status |
| 18 | Separate verifier configuration | S/U | Separate mode and offline verifier declared; prior structural gate passed; actual isolation not runnable here |
| 19 | Solution explanation quality | S | Metadata and README describe exact interval refinement and saturation crossing reconstruction |
| 20 | Solution quality | E | Shipped expected result, endpoint event diagnostic, 200 varied cases and 3,444 independent point checks agree |
| 21 | Solvability | E/U | Genuine reference passes three local entrypoint runs; corrected official containerized oracle not yet run |
| 22 | Structured data schema | E | Exact top-level and per-query keys, digest, reduced fractions, ordered results and sealed equality enforced |
| 23 | Task name | S | Three-word lowercase slug with required organization prefix once; previously passed official structural check |
| 24 | Task security | E/U | Submitted code never executed by verifier; five local attack families rejected, actual container security unrun |
| 25 | Metadata schema | S | Version, author, field, method explanations, resources, timeouts and verifier policy parsed and checked |
| 26 | Test-instruction alignment | S | Each output field, rational canonicalization, digest, event order, epoch sidedness and clipping semantics appear in public instruction |
| 27 | Typos and contradictions | S | Rational-string versus top-level numeric seed language corrected; full contract manually reviewed; external reviewers may find more |
| 28 | Verifiability | E | Deterministic exact results and complete golden equality; malformed and partial attempts score zero |
| 29 | Verification explanation quality | S | Metadata correctly names independent provenance oracle, fixed synthetic input and artifact-only verification |
| 30 | Verifier execution isolation | S/U | Test Dockerfile bakes tests; agent image has input/starter only; no Docker run available |
| 31 | Artifact efficiency | S | One declared result JSON, under 100 KB and the only data transferred from agent to grader |
| 32 | Expert time estimate | S/U | Four-hour focused expert estimate disclosed; not an experimentally measured human completion time |
| 33 | Resource configuration | S | Two CPUs, 4 GB memory, 10 GB disk, no GPU, agent network public, verifier offline, valid timeouts |
| 34 | Reviewability | S | Small fixed input, explicit README sections, independent generator/oracle and recorded reproducible probes |
| 35 | Verifier rigor | E | Strict complete result check; missing, stub, partial, symlinked and spoofed artifacts all fail locally |
| 36 | Instruction completeness | S | Input and output absolute paths, event order, calibration epochs, saturation crossings, query definitions and canonical digest fully specified |

## Nine-stage release status and run-audit assessment

1. **Structural**: previous official pass; the repaired archive has been inspected locally for allowed layout, full metadata, exactly one organization prefix, prohibited signatures, parser validity, executable permissions, byte-exact final sentence, and stray files. A new official upload has not occurred.
2. **Authorship**: previous official pass; the instruction's numeric sentence was changed minimally to remove an actual contradiction. The revised instruction has been manually reviewed, but the hosted classifier must be rerun.
3. **Similarity**: previous official pass; no core abstraction, environment, output schema or verifier assertion changed. Relative to the recoverable catalogue, the defining event/saturation interaction remains distinct. A complete private-corpus swap test is impossible locally.
4. **Reference**: previous official failure diagnosed above; the corrected reference scores `1` three times through the actual local shell entrypoint with the adapter and the no-change baseline scores `0` three times. The exact pinned upstream pair in Docker is not tested.
5. **Quality**: all 36 recovered checklist criteria individually assessed above; no external review score is invented.
6. **Anti-cheat**: five distinct executed local attempts all score zero; post-attack reference scores one. The hosted adversarial probe is outstanding.
7. **Easiness**: three explicit local partial strategies all fail, but the requested real lighter frontier-agent `0/3` result cannot be asserted.
8. **Difficulty**: calibrated by design toward a low, nonzero solve rate in the accepted 1–6/8 band, targeting 1–3 successes, not zero. There are no completed hosted trials, so no observed 8-run number exists.
9. **Run audit**: source inspection finds a single contractual interpretation after the numeric-string correction; the verifier ignores exit codes/status claims and runs without executing agent code. Local shallow failures trace to missing interior saturation crossings and wrong-sided calibration epochs. No refusal, environment-break or timeout-driven failure occurred in any completed local trial. Hosted trajectory-level reward-hacking/refusal/timing review remains unrun.

**Release classification:** valid local repair candidate, not a certified successful nine-stage submission. The unchanged pinned plugin and verifier command have been checked against the public documentation. A real upstream-package/container oracle rerun is the decisive next gate; do not claim the repaired package passed official reference verification until that run scores one on all attempts.
