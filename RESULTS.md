# Attribute Gate: first frozen study

This is a native QuAC extension study on six pinned CPython 3.12.12 modules, not a reproduction of the paper's benchmark tables. The cohort contains 192 slots selected by hash before inference, from 446 eligible slots. The first run completed all three policies and all 576 arm-slot records.

## Main result

The strict full-attribute gate reduced no-new-checker-error annotation coverage from 123/192 (64.06%) with native QuAC to 95/192 (49.48%): a loss of 28 slots, or 14.58 percentage points. The coverage-first control also achieved 123/192. The strict gate had one gain, 29 losses and 162 ties against each control under the registered criterion.

| Policy | Non-trivial predictions | Abstentions | No new checker errors | Entire annotated fixture error-free | New diagnostic messages |
|---|---:|---:|---:|---:|---:|
| Native QuAC | 153 | 39 | 123 | 7 | 71 |
| Coverage-first | 153 | 39 | 123 | 7 | 72 |
| Full gate | 109 | 83 | 95 | 3 | 50 |

The strict policy issued 44 fewer suggestions. Fewer total new diagnostic messages do not establish better useful coverage when the policy also abstains more often. All policies use the same 192-slot denominator. A separate fresh execution completed and passed the same independent checks. All predictions, checker evaluations and aggregate summaries match byte for byte. Of the 90 registered scientific JSON files, 59 are byte-identical and 31 differ. Native candidate enumeration order and floating-point score roundoff varied; candidate attribute sets and retained class sets match after alignment by class name. Both runs are retained, including changed query hashes and one checker deviation statistic. No third run or tuning was performed. See `REPRODUCTION.json` for the exact comparison.

## The single gain is less precise

For `TextWrapper._handle_long_word(reversed_chunks)`, native QuAC suggested `_typeshed.SupportsItemAccess[int, Sequence[str]]`. The coverage-first control suggested `MutableSequence[Sequence[str]]`. Both introduced checker diagnostics. The strict gate suggested `MutableSequence[Any]`, which introduced none. Its unresolved element type can suppress checking; this is not evidence of a precisely correct annotation. Predictions containing nested `Any` increased from 21 with native QuAC to 29 with the gate, despite the gate producing fewer predictions overall.

For `difflib.HtmlDiff.make_table(numlines)`, native and coverage-first suggested `int` without new diagnostics; the strict gate abstained. For `statistics.mean`'s return, native and coverage-first suggested `float` without new diagnostics; the gate abstained. These are recorded checker outcomes, not human-validated ground truth.

## Verification and limits

An independent 80-digit Decimal implementation checked 45,087 native score values across 980 actual query calls. Candidate databases matched across policies for every module. Independent AST checks confirm that each baseline/annotated pair differs only in its single intended annotation, and independently parsed checker output reproduces the diagnostic differences. All frozen source and execution hashes passed.

Many fixtures had existing checker errors: 144 of native QuAC's 153 checked slots had baseline diagnostics. The registered measure is absence of *new* diagnostics, not absence of errors. Only seven native and three gated annotated fixtures were entirely error-free. Static acceptance is not runtime soundness, caller compatibility or a proof of type correctness. Nested `Any`, control-flow-insensitive requirements, fixed six-module selection, current dependency versions and native tie behaviour constrain interpretation. No population significance, original speedup or universal improvement claim is made.

The paper already discusses query ranking weaknesses, type-checker integration and several other relevant failure modes. This work implements and measures a bounded policy comparison, then provides a practical review tool. It does not claim to have originated attribute filtering or a new type system.

The author example compatibility preflight reproduced the documented predictions but emitted 32 error-level and four warning-level log lines. Those logs remain available. No author source was changed. Native code and the checker ran locally on CPU; no model or paid API was used.
