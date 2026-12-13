# Attribute Gate — prospective QuAC extension study

This protocol precedes inference or checker outcomes on the cohort. The six source modules and hash-selected slots are fixed in `inputs/INPUT_FREEZE.json` and `inputs/slots.json`.

## Question and scope

Does requiring full observed-attribute coverage before accepting a native QuAC class suggestion improve the number of useful, non-trivial annotations on unseen real Python code, compared with native QuAC and a maximum-coverage ranking control?

The target is a bounded implementation of a weakness and extension already discussed in QuAC section 6.4.7 and 7.1. Attribute filtering and type-checker validation are not claimed as new ideas. A class having all requested attribute names does not guarantee correct method signatures, container parameters or Python operational semantics.

## Inputs

CPython 3.12.12 standard-library modules: textwrap, shlex, colorsys, quopri, difflib and statistics. Raw files are pinned. A documented AST transformation removes existing annotations and writes renamed `corpus_` modules; it does not change function statements. This is a new source corpus, not the paper's 21 benchmark reproduction. Standard-library code and its imports are trusted vendor sources; no arbitrary downloaded target project is imported.

Eligible slots are direct module function parameters/returns and direct class method parameters/returns. Exclude method self/cls and constructor returns as the original tool does. Include variadics even if the native tool cannot infer them. Select the first 192 eligible slots ordered by SHA256(`quac-slot-v1|module|class|function|slot`), or all if fewer. No filtering by a method's output, success, type or checker result. All three arms share the same selected denominator.

## Three fixed arms

- **native:** unchanged pinned QuAC revision 148886944fb193ed0d061a58b2db8c812479319a.
- **coverage-first:** at each class-query call retain candidates with the maximum number of requested attributes present, then let the native BM25 score, score threshold, tie handling and type-parameter recursion select among them. If none fully cover, partial suggestions remain possible. No new weighting is tuned.
- **full gate:** at each class-query call retain only classes covering every requested attribute. If none qualify, return the native empty-query representation and preserve abstention. All other runtime-class shortcuts, graphs, type-parameter recursion, threshold 0.1 and fallback semantics remain native.

Wrappers change no author source file. Pin Python/dependency versions and PYTHONHASHSEED=0. Log original scores, candidate attribute sets, selected subsets and source locations for each actual query. The code's variable names mentioning cosine similarity do not mean a normalized probability: the current score is BM25. No model calls or training.

## Independent evaluation

No type checker is used by either proposed policy to choose a candidate. For each selected slot and arm, insert only that slot's non-trivial prediction into the otherwise untyped source. Use the pinned mypy version with Python 3.12, `--check-untyped-defs --ignore-missing-imports --no-incremental --show-error-codes --no-error-summary --no-pretty`. Run matching baseline and annotated files with the same import preamble. Preserve complete stdout/stderr and exit status. A new diagnostic is an annotated error tuple (line, message, code) absent from the baseline after normalizing the file path. Report baseline errors separately; no-new-error is not a soundness claim.

Primary: count selected slots with a non-trivial, representable prediction and no new checker diagnostic; divide by all selected slots. Compare full gate minus native, and also full gate minus coverage-first. Secondary: non-trivial predictions, abstentions, unrepresentable annotations, new diagnostic counts, complete zero-error files, and module-level gains/losses. None/Any remain trivial; nested Any is retained and reported. No unseen-caller, runtime-correctness or human ground-truth claim. No population significance claim from six chosen modules.

A module's native execution exception or unsupported syntax is a retained failure, not a zero-accuracy observation or a reason to replace the module. Stop the first run on such failures; any compatibility amendment must be recorded prospectively before a new complete execution. Never tune policy parameters against cohort outcomes.

## Independent checks and reproduction

Before execution, implement an independent scalar/Decimal BM25 checker and independent candidate-set subset checks. Validate each native query's scores, policy subset and ranking with explicit tie tolerance; never force a unique class when scores tie. Validate exact selected-slot coverage, annotation insertion and raw checker-diagnostic differences. Run a second complete execution in a new directory with the same environment; scientific JSON/predictions must match byte for byte, while timestamps, elapsed measurements and raw log timestamps are excluded explicitly. Preserve first outputs, failures and every amendment.

The interactive application will show an actual suggestion, missing attributes, checker evidence and abstentions; users can inspect source and export a review. It must distinguish a recorded result from a new checker execution. No claim of a new type system, reproduction of published speedups, or universally correct annotations.
