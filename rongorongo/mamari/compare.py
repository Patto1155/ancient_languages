"""Retrospective comparison of Mamari editions and POLYLUNAR night lists."""
import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
import zipfile
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PREFIX = [40, 40, 40, 390, 41]
ARCHIVE = '1f6d5ac121b70770e29f8bc85f27af9069221c5dfea7e20613462f71c795759d'


def snapshot():
    data = (ROOT / 'snapshot/ga_lstm/tablets/tablets.json').read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    if sha != '92d1a2946e7325ad61345dc49706e74a0181dac6991b4c2a62e878c6f2cd098c':
        raise ValueError('Unexpected snapshot')
    lines = json.loads(data)['C']
    return [[int(x) for x in re.findall(r'\d+', lines[f'Ca{i}'])] for i in (6, 7, 8)]


def runs(values, target):
    return [len(list(g)) for k, g in groupby(values) if k == target]


def sections(lines):
    # Match within lines, then read the intervals across line breaks.
    stream, boundaries = [], []
    for line in lines:
        for i in range(len(line)):
            if line[i:i+2] == [390, 41]:
                end = i + 4
                if line[i+2:i+4] not in ([315, 41], [375, 41], [378, 41]):
                    raise ValueError('Unexpected divider head')
                if line[end:end+4] == [670, 8, 78, 711]:
                    end += 4
                elif end != len(line):
                    raise ValueError('Unexpected divider tail')
                boundaries.append((len(stream)+i, len(stream)+end))
        stream.extend(line)
    intervals = [stream[a:b] for (_, a), (b, _) in zip(boundaries, boundaries[1:])]
    return dict(count_40=stream.count(40), count_41=stream.count(41),
                dividers=len(boundaries), interval_counts=[x.count(40) for x in intervals],
                pure_intervals={str(i): len(x) for i, x in enumerate(intervals, 1)
                                if x and set(x) == {40}},
                within_line_runs=[r for line in lines for r in runs(line, 40) if r >= 5],
                continuous_runs=[r for r in runs(stream, 40) if r >= 5])


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE:
        raise ValueError('Unexpected POLYLUNAR release')
    with zipfile.ZipFile(path) as z:
        text = z.read('POLYLUNAR/EPolyCal_dataset.csv').decode('utf-8-sig')
    columns = list(zip(*csv.reader(io.StringIO(text)), strict=True))[1:]
    masks = {}
    for name, *nights in columns:
        while nights and not nights[-1]:
            nights.pop()
        masks[name] = ''.join('1' if 'kore' in night else '0' if night else '?' for night in nights)
    return masks


def atlas(original, revised):
    path = ROOT / 'atlas/local/atlas.sqlite'
    with sqlite3.connect(path.as_uri() + '?mode=ro', uri=True) as db:
        for ed in ('rongopy', 'ceipp', 'barthel', 'fischer', 'rrtop'):
            lines = []
            for i in (6, 7, 8):
                label = f'Ca{i}' if ed == 'rongopy' else f'Ca{i:02}'
                lines.append([c for c, in db.execute(
                    'SELECT code FROM marks WHERE line=? ORDER BY seq', (ed+'/'+label,))])
            flat = sum(lines, [])
            if ed == 'rongopy':
                assert lines == original
            else:
                assert lines[2] == revised[2]
                assert (flat.count(40), flat.count(41)) == (26, 16)
            if ed == 'ceipp':
                assert lines == revised
            print(ed, flat.count(40), flat.count(41))
        controls = {}
        for line, in db.execute("SELECT id FROM lines WHERE edition='ceipp' ORDER BY id"):
            codes = [c if s == 'numbered' else None for c, s in db.execute(
                'SELECT code,status FROM marks WHERE line=? ORDER BY seq', (line,))]
            long = [n for n in runs(codes, 40) if n >= 5]
            if long:
                controls[line] = long
        print('CEIPP whole-line controls', controls)
        assert controls == {'ceipp/Ca07': [6], 'ceipp/Ca08': [5]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--atlas', action='store_true')
    parser.add_argument('--archive', type=Path)
    args = parser.parse_args()
    original = snapshot()
    revised = [*original[:2], PREFIX + original[2]]
    masks = json.loads((HERE / 'kore.json').read_text())
    if args.archive:
        assert masks == extract(args.archive)
    assert len(masks) == 48
    result = {'snapshot': sections(original), 'ceipp_projection': sections(revised)}
    assert result['ceipp_projection']['pure_intervals'] == {'2': 6, '5': 5}
    assert result['snapshot']['dividers'] == 7
    for name, mask in masks.items():
        lengths = runs(mask, '1')
        if name.startswith('RPN') or lengths == [6, 5]:
            result[name] = lengths
    assert [k for k in masks if runs(masks[k], '1') == [6, 5]] == ['RPN1', 'RPN2', 'RPN3']
    assert result['RPN4'] == [7]
    print(json.dumps(result, indent=2))
    if args.atlas:
        atlas(original, revised)


if __name__ == '__main__':
    main()
