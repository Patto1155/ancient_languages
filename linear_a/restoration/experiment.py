"""Leave-one-site-out exact-context restoration of raw stone-vessel signs."""
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DAMAGE = chr(0x1076B)
DIVIDER = chr(0x10101)


def eligible_sign(char):
    return 0x10600 <= ord(char) <= 0x10656


def context(text):
    return all(eligible_sign(c) or c == DIVIDER for c in text)


def evaluate(rows):
    masks, gaps = [], []
    for site in sorted({row['site'] for row in rows}):
        templates = defaultdict(lambda: defaultdict(set))
        frequency = Counter()
        for row in rows:
            if row['site'] == site:
                continue
            stream = row['stream']
            frequency.update(c for c in stream if eligible_sign(c))
            for pos in range(2, len(stream) - 1):
                left = stream[pos-2:pos]
                for width in range(4):
                    right = stream[pos+width:pos+width+2]
                    fill = stream[pos:pos+width]
                    if (len(right) == 2 and context(left + right)
                            and all(eligible_sign(c) for c in fill)):
                        templates[left, right][fill].add(row['name'])
        baseline = frequency.most_common(1)[0][0]
        for row in rows:
            if row['site'] != site:
                continue
            stream = row['stream']
            for pos in range(2, len(stream) - 2):
                left, target, right = stream[pos-2:pos], stream[pos], stream[pos+1:pos+3]
                if not context(left + right) or not (eligible_sign(target) or target == DAMAGE):
                    continue
                candidates = templates[left, right]
                event = dict(name=row['name'], site=site, offset=pos, left=left, right=right,
                             candidates={k:sorted(v) for k,v in sorted(candidates.items())})
                if target == DAMAGE:
                    gaps.append(event)
                else:
                    masks.append(dict(event, target=target, baseline=baseline))
    return masks, gaps


if __name__ == '__main__':
    records = json.loads((HERE.parent / 'corpus_snapshot.json').read_text())
    rows = [dict(r, stream=r['transcription'].replace('\n', '')) for r in records
            if r['support'] == 'Stone vessel']
    masks, gaps = evaluate(rows)
    covered = [m for m in masks if len(m['candidates']) == 1]
    summary = dict(records=len(rows), sites=len({r['site'] for r in rows}), masks=len(masks),
                   unique=len(covered), correct=sum(m['target'] in m['candidates'] for m in covered),
                   baseline_correct=sum(m['target']==m['baseline'] for m in covered),
                   eligible_damage=len(gaps), unique_damage=sum(len(g['candidates'])==1 for g in gaps))
    print(json.dumps(summary))
    (HERE / 'results.json').write_text(json.dumps(dict(summary=summary, masks=masks, damage=gaps),
                                                  ensure_ascii=False, indent=2) + '\n')
