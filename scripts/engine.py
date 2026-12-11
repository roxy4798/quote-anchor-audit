"""Compare literal quotation anchors across two supplied document revisions."""
from checks import array, digest, identifier, record, string


def occurrences(text, pattern):
    """Yield all starts, including overlaps, in linear time (KMP)."""
    failure = [0] * len(pattern)
    matched = 0
    for index in range(1, len(pattern)):
        while matched and pattern[matched] != pattern[index]:
            matched = failure[matched - 1]
        if pattern[matched] == pattern[index]:
            matched += 1
        failure[index] = matched
    matched = 0
    for index, character in enumerate(text):
        while matched and pattern[matched] != character:
            matched = failure[matched - 1]
        if pattern[matched] == character:
            matched += 1
        if matched == len(pattern):
            yield index + 1 - matched
            matched = failure[matched - 1]


def locate(text, quote, prefix, suffix):
    pattern = prefix + quote + suffix
    spans = []
    count = 0
    for start in occurrences(text, pattern):
        count += 1
        if len(spans) < 3:
            start += len(prefix)
            spans.append([start, start + len(quote)])
    literal_count = count
    if prefix or suffix:
        literal_count = sum(1 for _ in occurrences(text, quote))
    return {"literal_count": literal_count, "qualified_count": count, "sample_spans": spans}


def classify(before, after):
    if before["qualified_count"] != 1:
        return "baseline_unresolved"
    if not after["literal_count"]:
        return "missing"
    if not after["qualified_count"]:
        return "context_changed"
    if after["qualified_count"] > 1:
        return "ambiguous"
    if before["sample_spans"] != after["sample_spans"]:
        return "offset_changed"
    return "same_offset"


def analyze(data):
    """Locate exact quotation anchors and compare code-point offsets across two revisions."""
    record(data, ("before", "after", "anchors"))
    before = string(data["before"], "before", 500_000)
    after = string(data["after"], "after", 500_000)
    anchors = array(data["anchors"], "anchors", 1, 128)
    if (len(before) + len(after)) * len(anchors) > 8_000_000:
        raise ValueError("revision length times anchor count exceeds 8,000,000 code points")
    reports = []
    seen = set()
    for anchor in anchors:
        record(anchor, ("id", "quote"), ("prefix", "suffix"))
        key = identifier(anchor["id"])
        if key in seen:
            raise ValueError("duplicate anchor id")
        seen.add(key)
        quote = string(anchor["quote"], "quote", 8192, minimum=1)
        prefix = string(anchor.get("prefix", ""), "prefix", 512)
        suffix = string(anchor.get("suffix", ""), "suffix", 512)
        old = locate(before, quote, prefix, suffix)
        new = locate(after, quote, prefix, suffix)
        reports.append({"id": key, "status": classify(old, new), "before": old, "after": new,
                        "quote_sha256": digest(quote)})
    return {"format_version": 1, "before_sha256": digest(before), "after_sha256": digest(after),
            "anchors": sorted(reports, key=lambda report: report["id"])}
