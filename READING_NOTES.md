# QuAC reading notes

Wu and Lemieux's OOPSLA 2024 paper combines attribute constraints, relation graphs for container parameters and BM25 class retrieval. All 30 pages of extracted text were read; algorithm 3 and retrieval equations were also inspected visually. Exact source coverage is in PAPER_READ_COVERAGE.json.

The work evaluates type annotations by correctness modulo mypy, coverage, container parameters, non-builtin types and runtime, with exact-match metrics on typed repositories. The paper explicitly identifies BM25 ranking a small class missing attributes above a larger class covering them. Signature-blind attributes, union types, variable reassignment and instance fields are separate limitations.

Type-checker integration, filtering predictions, and ensemble methods are already proposed in section7.1; type-checker validation also appears in earlier TypeWriter/Typilus work. Do not claim these ideas as newly discovered. A useful extension needs an actual bounded implementation, a strong comparison, and an evaluation beyond passing the same filter used for selection.

The pinned author class_query.py was fully read. It constructs a candidate attribute matrix from builtins, standard protocols, Typeshed and reachable runtime classes, with k1=1.5,b=0.75. query returns the full native argsort ranking when the maximum score is positive. The full AST inference pipeline dynamically imports the target project. No target project or author code has yet been executed. The 1.7GB replication archive was not downloaded; the local machine has about13GiB free, and current GitHub excludes benchmarks. Native component work is feasible, but no protocol or outcome is selected yet.

Possible research direction: inspect source-bound BM25 suggestions with explicit attribute coverage and bounded contextual checking, while retaining abstentions and losses on held-out caller constraints. Merely guaranteeing the selected class contains observed attribute names is set inclusion, not proof of type correctness. Container signatures and argument/return types must remain separate.

Current-role and admissions pages differ in date: the main homepage's July2026 update says admitting for2027/28, whereas the prospective page still gives2025/26 quantities and dates. The explicit application instructions and subject-prefix requirement are saved, not treated as a current seat guarantee. No contact was made.
