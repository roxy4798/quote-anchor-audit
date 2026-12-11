# Quote Anchor Audit

![Project mark](assets/mark.svg)

When a policy changes, a quotation can survive while its section, speaker or surrounding sentence changes. Editors, researchers and review agents can audit many existing citations against two plain-text snapshots. Each result includes both match counts, checkable spans and content digests.

## Install and run

Use a checkout of this directory with Python 3.11 or later. No packages or service credentials are needed. From the checkout run:

```sh
python scripts/run.py examples/retention.json
```

To install for Codex, copy the checkout to `.agents/skills/quote-anchor-audit` in the target project. See [host support](docs/compatibility.md) for other environments and evidence levels.

| Input | A question it answers | Expected result |
| --- | --- | --- |
| [Retention policy](examples/retention.json) | Did an amendment preserve both quoted durations? | The retention quote moved to a new offset. The old appeal duration disappeared. |
| [Service levels](examples/service-levels.json) | Which service tier promises a 24-hour response? | The Gold prefix still selects one span. The unqualified quote now matches two. |
| [Interview transcript](examples/transcript.json) | Can we reuse a previously attributed interview excerpt? | The literal survives under Mina. Léa's prefix no longer qualifies it. The previously unattributed quote already had two baseline matches. |

Substitute any example path in the command. Exit 0 means analysis completed, including reports with missing quotations. Input failures exit 2 with a JSON error on stderr. Output can be piped into another agent without displaying the source documents.

## How to read the report

The [input schema](schemas/input.json) accepts two text revisions and an array of anchors. A prefix must end immediately before the quote. A suffix must start immediately after it. Empty context applies no constraint. Matching uses unmodified Unicode code points. The literal and qualified counts include overlapping occurrences. Each side reports the first three qualified spans in ascending order as half-open code-point offsets. For example, a span `[2, 5]` corresponds to `text[2:5]` in Python. JavaScript string indices use UTF-16 code units and need conversion for supplementary characters.

The baseline must have exactly one qualified match. Otherwise `baseline_unresolved` takes precedence. With a unique baseline, the revised result may be `missing` (zero literals), `context_changed` (literal present, no qualified match), `ambiguous` (multiple qualified matches), `offset_changed` or `same_offset`. A matching span establishes that the exact characters occur at the indicated position. Identical wording in a different passage can still match. Interpretation and factual accuracy require source review.

The [engine](scripts/engine.py) uses a prefix table to search both snapshots in linear time per anchor. It retains three spans regardless of the number of matches. The [CLI](scripts/run.py) rejects duplicate JSON keys, nonstandard constants and malformed Unicode. Input is capped at 4 MiB, each document at 500,000 code points and the sum of revision lengths times the number of selectors at 8 million. Detailed field limits appear in the schema. Document and quote hashes cover UTF-8 text after JSON decoding. They identify content and provide no proof of origin.

## Related work

The W3C TextQuoteSelector describes exact text with optional surrounding context. Hypothesis published a browser library for mapping quotes to DOM ranges. This tool uses those established ideas for a different artifact: a paired revision audit with baseline ambiguity, literal-versus-qualified counts, offset receipts and SHA-256 digests. It accepts plain text and has its own JSON contract. It does not implement a W3C annotation processor or browser anchoring. [W3C Web Annotation](https://www.w3.org/TR/annotation-model/#text-quote-selector) · [Hypothesis DOM anchoring](https://github.com/hypothesis/dom-anchor-text-quote)

## Evaluation and security

On local Windows CPython 3.13.12 all 9 tests passed. The [labeled fixture benchmark](benchmarks/run.py) classified 7/7 anchors correctly. A first-occurrence baseline classified 4/7. These small authored fixtures exercise the documented decisions. They do not estimate accuracy on outside corpora. Tests also compare overlapping matches against an independent exhaustive oracle on short binary strings, exercise malformed Unicode and check CLI determinism.

```sh
python -m unittest discover -s tests -v
python benchmarks/run.py
```

Only the explicit input file is opened by the analyzer. Text is never evaluated or fetched. Hashes and positions can disclose information about a known document, so share reports with authorized recipients. Fuzzy matching, OCR correction, normalization and semantic verification are outside the current implementation. See [security reporting](SECURITY.md) and [contribution guidance](CONTRIBUTING.md).

[Release checks](evaluations/release-checks.md) · [Independent review](evaluations/independent-review.md) · [Candidate selection](research/selection.md) · [Host compatibility](docs/compatibility.md)
