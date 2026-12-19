"""Generate observable trials. Text, encoding keys and eligible sites stay here."""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from random import Random

from morpheme_structure import syllabify_word
from .observation import Gap, Inscription, Mark, Sample

ROLES = (
    "particle", "phonetic_complement", "semantic_classifier", "boundary",
    "repetition", "detached_detail", "space", "artefact",
)
HUMAN = frozenset("poki taŋata ariki matua koro vahine vie taina nua tamaiti oromatua uka".split())
NUMERALS = frozenset("tahi rua toru ha rima ono hitu va'u iva aŋahuru".replace("'", "").split())
PARTICLES = ("e", "te")
GAP = 0


@dataclass(frozen=True)
class Piece:
    glyph: int
    final_word: str = ""
    logographic: bool = False
    following_omission: str = ""
    phrase_end: bool = False
    starts_repeat: bool = False


def canvas(source, seed):
    rng = Random(seed)
    vocab = sorted({word for phrase in source for word in phrase})
    syllables = {word: tuple(syllabify_word(word)) or ("?",) for word in vocab}
    keys = [(kind, unit) for kind, units in (
        ("word", vocab), ("cv", sorted(set().union(*syllables.values())))
    ) for unit in units]
    shuffled = rng.sample(range(1, len(keys) + 1), len(keys))
    codes = dict(zip(keys, shuffled))
    logograms = {word for word in vocab if rng.random() < .38} | (HUMAN & set(vocab))
    particle = rng.choice(PARTICLES)
    ligatures = {}
    next_code = 2 * len(keys) + 1

    # Copies repeat input passages, then get independently written and damaged.
    passages = list(source)
    passages.extend(rng.sample(passages, round(.12 * len(passages))))
    rng.shuffle(passages)
    stream = []
    for phrase in passages:
        if len(phrase) >= 4 and rng.random() < .10:
            start = rng.randrange(len(phrase) - 1)
            fragment = phrase[start:start + rng.randint(1, 3)]
            phrase = phrase[:start] + fragment + phrase[start:]
        written = []
        for index, word in enumerate(phrase):
            if rng.random() < (.42 if word == particle else .075):
                if written and word == particle:
                    written[-1] = replace(written[-1], following_omission=word)
                continue
            logographic = word in logograms
            signs = [codes["word", word]] if logographic else [
                codes["cv", syllable] for syllable in syllables[word]]
            visible = []
            for glyph in signs:
                if rng.random() < .025:
                    glyph = rng.choice(shuffled)
                if rng.random() < .20:
                    glyph += len(keys)
                if rng.random() < .07:
                    glyph = GAP
                visible.append(glyph)
            repeats = (word in phrase[max(index - 3, 0):index]) or word in NUMERALS
            pieces = [Piece(glyph) for glyph in visible[:-1]]
            pieces.append(Piece(visible[-1], word, logographic, starts_repeat=repeats))
            if written and written[-1].glyph and pieces[0].glyph and rng.random() < .07:
                pair = (written[-1].glyph, pieces[0].glyph)
                glyph = ligatures.setdefault(pair, next_code + len(ligatures))
                written[-1] = replace(pieces[0], glyph=glyph)
                pieces = pieces[1:]
            written.extend(pieces)
        if written:
            written[-1] = replace(written[-1], phrase_end=True)
            stream.extend(written)

    lines, gaps = [], []
    candidates = defaultdict(list)
    complements = defaultdict(list)
    hosts = defaultdict(list)
    i = 0
    silhouettes = {}
    while i < len(stream):
        line = stream[i:i + rng.randint(45, 105)]
        lines.append(tuple(piece.glyph for piece in line))
        i += len(line)
        for j, (left, right) in enumerate(zip(line, line[1:]), 1):
            if not left.glyph or not right.glyph:
                continue
            for piece in (left, right):
                if piece.glyph not in silhouettes:
                    silhouettes[piece.glyph] = rng.random()
            width = max(.06, rng.gauss(.45 + .11 * left.phrase_end, .18))
            upper = max(.02, width + .35 * silhouettes[left.glyph] + rng.gauss(0, .12))
            index = len(gaps)
            gaps.append(Gap(len(lines) - 1, j, width, upper))
            # Mark damage: censored candidate locations share the same risk in all roles.
            if rng.random() < .09:
                continue
            candidates["artefact"].append(index)
            if left.following_omission:
                candidates["particle"].append(index)
            if left.logographic:
                complements[syllables[left.final_word][-1]].append((left.final_word, index))
                if left.final_word in HUMAN:
                    candidates["semantic_classifier"].append(index)
            if left.phrase_end:
                candidates["boundary"].append(index)
            if left.starts_repeat:
                candidates["repetition"].append(index)
            hosts[left.glyph].append(index)
            if upper > .79:
                candidates["space"].append(index)
    # Choose one supported final syllable per generated inscription.
    # Require at least three underlying words, so a complement can span logograms.
    viable = [entries for entries in complements.values()
              if len({word for word, _ in entries}) >= 3]
    ranked = sorted(viable, key=len, reverse=True)
    size = len(ranked[0])
    comparable = [entries for entries in ranked[:3] if len(entries) >= .8 * size]
    candidates["phonetic_complement"] = [index for _, index in rng.choice(comparable)]
    frequent_hosts = sorted(hosts, key=lambda glyph: len(hosts[glyph]), reverse=True)
    size = len(hosts[frequent_hosts[0]])
    comparable_hosts = [glyph for glyph in frequent_hosts[:3] if len(hosts[glyph]) >= .8 * size]
    candidates["detached_detail"] = hosts[rng.choice(comparable_hosts)]
    return Inscription(tuple(lines), tuple(gaps)), candidates


def write_marks(inscription, indices, attached, rng):
    return Sample(inscription, tuple(
        Mark(index, min(1., max(0., rng.gauss(
            .26 if close else .49, .18))))
        for index, close in zip(indices, attached)
    ))


def trial(inscription, candidates, role, count, rng):
    """Exactly count visible marks, with 10% mean background contamination."""
    mistakes = sum(rng.random() < .10 for _ in range(count))
    pool = candidates[role]
    if len(pool) < count - mistakes:
        raise ValueError(f"{role}: {len(pool)} eligible gaps for {count - mistakes} marks")
    true_sites = rng.sample(pool, count - mistakes)
    false_sites = rng.sample(candidates["artefact"], count)
    used = set(true_sites)
    false_sites = [index for index in false_sites if index not in used][:mistakes]
    return write_marks(inscription, true_sites + false_sites,
                       [role == "detached_detail"] * len(true_sites) + [False] * mistakes, rng)


def shuffle_sites(sample, rng):
    # Preserve observed count, identity and within-line burden, plus mark offset geometry.
    by_line = defaultdict(list)
    for index, gap in enumerate(sample.inscription.gaps):
        by_line[gap.line].append(index)
    counts = Counter(sample.inscription.gaps[mark.gap].line for mark in sample.marks)
    draws = {line: iter(rng.sample(by_line[line], n)) for line, n in counts.items()}
    return Sample(sample.inscription, tuple(
        Mark(next(draws[sample.inscription.gaps[mark.gap].line]), mark.distance_from_left)
        for mark in sample.marks
    ))
