"""Leave one site out. Predict a masked row's label or exact amount."""
import hashlib
import json
import random
import re
import urllib.request
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

URL = "https://github.com/ryanpavlicek/pyaegean/releases/download/damos-corpus-v2/damos-corpus.json"
SHA = "eab9ccdfc4324b62f015bccd5e3f917f256cab8c058840842127eadecfbca2d2"


def fetch():
    with TemporaryDirectory() as tmp:
        file = Path(tmp) / "damos.json"
        urllib.request.urlretrieve(URL, file)
        data = file.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Unexpected DAMOS release hash")
    return json.loads(data)["documents"]


def runs(doc):
    # One explicit uppercase label and one positive quantity, optionally a unit.
    # Break on all other rows, including uncertain text and changes of face.
    seq = []
    previous = 0
    for line in doc["content"].splitlines():
        m = re.fullmatch(r"\s*\.(\d+)\s+(?:[a-z]+(?:-[a-z]+)*\s+(?:[,/]\s+)*)*"
                         r"([A-Z]{2,})(?:\s+[A-Z])?\s+([1-9]\d*)\s*", line)
        if not m or int(m[1]) != previous + 1:
            if len(seq) >= 3:
                yield seq
            seq = []
        if m:
            previous = int(m[1])
            seq.append((m[2], m[3]))
    if len(seq) >= 3:
        yield seq


def triples(seq):
    return zip(seq, seq[1:], seq[2:])


def evaluate(train, test):
    freq = Counter()
    pairs = Counter()
    for _, seq in train:
        freq.update(y for _, y, _ in triples(seq))
        pairs.update(zip(seq, seq[1:]))
    vocab = sorted(freq)
    base = max(vocab, key=freq.get)

    def predict(left, right):
        # Smoothed adjacent counts with unigram correction.
        return max(vocab, key=lambda y: ((pairs[left, y]+1)*(pairs[y, right]+1)
                                         / (freq[y]+len(vocab)), freq[y]))

    hits = baseline = n = unseen = same = 0
    differences = Counter()
    for doc, seq in test:
        for left, y, right in triples(seq):
            correct = predict(left, right) == y
            hits += correct
            baseline += base == y
            differences[doc] += correct - (base == y)
            unseen += y not in freq
            same += left == y == right
            n += 1
    rng = random.Random(712)
    shuffled = []
    for _ in range(500):
        shuffled.append(sum(predict(a, b) == y for _, seq in test
                            for a, y, b in triples(rng.sample(seq, len(seq)))))
    return dict(train_tablets=len(set(d for d, _ in train)), train_targets=freq.total(),
                test_tablets=len(differences), test_runs=len(test), test_targets=n,
                unseen=unseen, homogeneous_triples=same, baseline_label=base,
                baseline_hits=baseline, adjacent_hits=hits,
                tablets_better=sum(v > 0 for v in differences.values()),
                tablets_worse=sum(v < 0 for v in differences.values()),
                shuffled_mean_hits=sum(shuffled)/len(shuffled),
                shuffled_range=[min(shuffled), max(shuffled)])


def main():
    docs = fetch()
    sites = {}
    for d in docs:
        if d["support"] == "tablet" and d["content"]:
            for run in runs(d):
                sites.setdefault(d["site"], []).append((d["id"], run))
    results = {}
    for col, task in enumerate(("label", "amount")):
        projected = {s: [(d, [row[col] for row in seq]) for d, seq in rows]
                     for s, rows in sites.items()}
        results[task] = {}
        for site, test in projected.items():
            train = [r for s in projected if s != site for r in projected[s]]
            results[task][site] = evaluate(train, test)
    print(json.dumps(dict(source_sha256=SHA, records=len(docs), folds=results), indent=2))


if __name__ == "__main__":
    main()
