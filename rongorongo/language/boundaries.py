"""Remove synthetic boundaries, fit PMI on anonymous glyphs, score exact spans."""
from itertools import accumulate
from statistics import mean
import json
from benchmark import load_splits, profiles, match, encode, SEEDS, TARGETS, stages, POOL_SIZE
from morpheme_structure import fit_transition_stats, segment_lines, LANG_DIR


def spans(lines):
    for i,line in enumerate(lines):
        pos = 0
        for unit in line:
            yield (i,pos,pos+len(unit)),unit
            pos += len(unit)


def experiment(lines, ref, noise, seed):
    visible,key = encode(lines,noise,seed)
    gold = [line for line in visible if line]
    raw = [[str(g) for unit in line for g in unit] for line in gold]
    model = fit_transition_stats(raw)
    result = {}
    actual = {k:key[u] for k,u in spans(gold) if key.get(u) in TARGETS}
    for mode in ('oracle','single','pmi_zero','pmi_harris'):
        if mode == 'oracle':
            pred = gold
        elif mode == 'single':
            pred = [[(int(g),) for g in line] for line in raw]
        else:
            pred = [[tuple(map(int,s.split('+'))) for s in line]
                    for line in segment_lines(raw,model,mode)]
        ranked,obs = profiles(pred)
        candidates = ranked[:POOL_SIZE]
        mapping = dict(zip(match(ref,candidates,obs),TARGETS))
        guessed = {k:mapping[u] for k,u in spans(pred) if u in mapping}
        correct = sum(actual.get(k)==w for k,w in guessed.items())
        bounds = lambda seq: {(i,j) for i,line in enumerate(seq)
                                for j in list(accumulate(map(len,line)))[:-1]}
        a,b = bounds(gold),bounds(pred)
        result[mode] = dict(boundary_f1=2*len(a&b)/(len(a)+len(b)),
                            type_hits=sum(key.get(u)==w for u,w in mapping.items()),
                            token_precision=correct/max(1,len(guessed)),
                            token_recall=correct/max(1,len(actual)),
                            token_f1=2*correct/max(1,len(guessed)+len(actual)))
    return result


if __name__ == '__main__':
    reference,tests = load_splits()
    ref = profiles(reference)[1]
    output = {}
    for split,lines in tests.items():
        for name in ('word_cipher','cv_only','mixed','variant'):
            runs = [experiment(lines,ref,stages()[name],s) for s in SEEDS]
            output[split+' '+name] = dict(runs=runs,means={
                mode:{k:mean(x[mode][k] for x in runs) for k in row}
                for mode,row in runs[0].items()})
    (LANG_DIR/'boundaries.json').write_text(json.dumps(output,indent=2)+'\n')
