"""Compare two Rongorongo encodings without changing the frozen corpus."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

from check import parse
from rongorongo.experiment import DATA, corpus, eligible, slots

ROOT = Path(__file__).resolve().parents[1]
WIDTHS = (2, 3, 4)
ORDERS = {'upstream': ('1', '5', '9'), 'horley_figure_2': ('1', '9', '5')}


def read(path):
    return json.loads((ROOT / path).read_text())


def audited_occurrences():
    audit = read('evidence_results/rongorongo_serialization_audit.json')
    if hashlib.sha256(DATA.read_bytes()).hexdigest() != audit['input_sha256']:
        raise ValueError('The delimiter audit and corpus use different snapshots')
    return {
        (item['line'], item['zero_based_hyphen_index']): item['raw']
        for item in audit['occurrences'] if not item['damaged']
    }


def reorder(lines, locations):
    updated = []
    changed = set()
    for table, line, tokens in lines:
        revised = tokens.copy()
        for index, (value, label, position, raw) in enumerate(tokens):
            key = (label, position)
            if key not in locations or key in changed:
                continue
            span = tokens[index:index + 3]
            if (raw != locations[key] or any(row[2] != position for row in span)
                    or tuple(row[0] for row in span) != ORDERS['upstream']):
                raise ValueError(f'Unexpected upstream components at {key}')
            revised[index + 1:index + 3] = span[1:][::-1]
            changed.add(key)
        if Counter(row[0] for row in tokens) != Counter(row[0] for row in revised):
            raise ValueError(f'The rewrite changed sign counts on {line}')
        updated.append((table, line, revised))
    if changed != set(locations):
        raise ValueError('A clear audited occurrence was missed')
    return updated


def optional_contexts(lines, width):
    empty, centers = slots(lines, width)
    matches = defaultdict(set)
    for center in centers:
        sign, flank, *_ = center
        if eligible(empty, center):
            matches[sign].add(flank)
    return len(centers), matches


def order_sensitivity(locations):
    cases = []
    for encoding in ('barthel_numeric_components', 'horley'):
        original = corpus(encoding, strict=True)
        revised = reorder(original, locations)
        for width in WIDTHS:
            original_total, original_hits = optional_contexts(original, width)
            revised_total, revised_hits = optional_contexts(revised, width)
            keys = original_hits.keys() | revised_hits.keys()
            changed_signs = sorted(sign for sign in keys if original_hits[sign] != revised_hits[sign])
            cases.append({
                'encoding': encoding,
                'width': width,
                'eligible_slots': [original_total, revised_total],
                'sign_200_matching_contexts': [len(original_hits['200']), len(revised_hits['200'])],
                'changed_contexts': {
                    sign: {'removed': sorted(original_hits[sign] - revised_hits[sign]),
                           'added': sorted(revised_hits[sign] - original_hits[sign])}
                    for sign in changed_signs
                },
            })
    return cases


def continuation_scan():
    rows = []
    suffix_windows = []
    pairs = defaultdict(Counter)
    for inscriptions in read('rongorongo/snapshot/ga_lstm/tablets/tablets.json').values():
        for line, text in inscriptions.items():
            words = text.removesuffix('*').split('-')
            numeric = []
            for position, word in enumerate(words):
                values = parse(word) if ':' not in word else ()
                numeric.extend((value, position) for value in (values or (None,)))
            for left, right in zip(numeric, numeric[1:]):
                if left[0] == 700 and right[0] in (400, 600):
                    join = 'same unit' if left[1] == right[1] else 'separate units'
                    pairs[f'700–{right[0]}'][join] += 1
            for index in range(len(numeric) - 4):
                window = numeric[index:index + 5]
                values = tuple(value for value, _ in window)
                positions = [position for _, position in window]
                if not all(values):
                    continue
                if values[:2] == (4, 522) or values[2:] in ((700, 600, 59), (700, 400, 59)):
                    row = {'line': line, 'hyphen_index': positions[0], 'numeric_components': values,
                           'raw': '-'.join(words[positions[0]:positions[-1] + 1]),
                           'prefix_whole_units': positions[0] != positions[1]
                           and parse(words[positions[0]]) == (4,) and parse(words[positions[1]]) == (522,)}
                    if values[:2] == (4, 522):
                        rows.append(row)
                    if values[2:] in ((700, 600, 59), (700, 400, 59)):
                        suffix_windows.append(row)
    return rows, suffix_windows, pairs


def main():
    locations = audited_occurrences()
    prefixes, suffixes, pairs = continuation_scan()
    result = {
        'orders': ORDERS,
        'changed_clear_occurrences': len(locations),
        'strict_optional_component_sensitivity': order_sensitivity(locations),
        'prefix_scan': prefixes,
        'suffix_scan': suffixes,
        'ordered_pair_occurrences': pairs,
        'additional_passage_witnesses': read('followup/passage_witnesses.json'),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
