"""Enrich the Rongorongo SQLite atlas with catalog metadata, parallel families, and consensus views.

Preserves all raw transcription tables unmodified and adds read-only analytical layers:
- glyph_catalog, rendering_catalog, ligature_catalog (unpacked from pinned Rongorongo.top corpus.json)
- parallel_edges, parallel_families (cross-object shared 4-gram leakage clusters on CEIPP)
- rrtop_shifted_edges view (non-destructive +1 join-edge displacement from synthesis/joins)
- edition_consensus view (CEIPP marks joined to anchored Barthel, Fischer, rongopy, and rrtop codes)
"""
from __future__ import annotations

import collections
import json
import re
import sqlite3


def _base_int(code: str | None) -> int | None:
    if not code:
        return None
    m = re.match(r'^(\d+)', str(code))
    return int(m.group(1)) if m else None


def install_catalog(db: sqlite3.Connection, api: dict | None) -> None:
    db.executescript("""
    DROP TABLE IF EXISTS glyph_catalog;
    DROP TABLE IF EXISTS rendering_catalog;
    DROP TABLE IF EXISTS ligature_catalog;
    CREATE TABLE glyph_catalog(
        code TEXT PRIMARY KEY,
        base_code INTEGER,
        meaning_en TEXT,
        meaning_ru TEXT,
        meaning_status TEXT,
        source_en TEXT,
        renderings_count INTEGER,
        occurrences_count INTEGER,
        url TEXT
    );
    CREATE INDEX by_glyph_base ON glyph_catalog(base_code);
    CREATE TABLE rendering_catalog(
        code TEXT PRIMARY KEY,
        glyph TEXT,
        occurrences_count INTEGER,
        url TEXT
    );
    CREATE TABLE ligature_catalog(
        code TEXT PRIMARY KEY,
        glyphs_json TEXT,
        parts INTEGER,
        occurrences_count INTEGER
    );
    """)
    if not api:
        return

    glyph_rows = []
    for g in api.get('glyphs', []):
        meaning = g.get('meaning') or {}
        if not isinstance(meaning, dict):
            meaning = {}
        glyph_rows.append((
            str(g['code']),
            _base_int(g['code']),
            meaning.get('en'),
            meaning.get('ru'),
            meaning.get('status'),
            meaning.get('source_en'),
            g.get('renderings_count'),
            g.get('occurrences_count'),
            g.get('url'),
        ))
    db.executemany(
        'INSERT INTO glyph_catalog VALUES (?,?,?,?,?,?,?,?,?)',
        glyph_rows,
    )

    rendering_rows = [
        (
            str(r['code']),
            str(r['glyph']) if r.get('glyph') is not None else None,
            r.get('occurrences_count'),
            r.get('url'),
        )
        for r in api.get('renderings', [])
    ]
    db.executemany(
        'INSERT INTO rendering_catalog VALUES (?,?,?,?)',
        rendering_rows,
    )

    ligature_rows = []
    for lig in api.get('ligatures', []):
        parts = lig.get('glyphs') or []
        ligature_rows.append((
            str(lig['code']),
            json.dumps(parts, ensure_ascii=False),
            len(parts),
            lig.get('occurrences_count'),
        ))
    db.executemany(
        'INSERT INTO ligature_catalog VALUES (?,?,?,?)',
        ligature_rows,
    )


def install_parallel_families(db: sqlite3.Connection, min_shared_4grams: int = 5) -> None:
    """Compute cross-object shared 4-gram leakage clusters over CEIPP unflagged numbered signs."""
    db.executescript("""
    DROP TABLE IF EXISTS parallel_edges;
    DROP TABLE IF EXISTS parallel_families;
    CREATE TABLE parallel_edges(
        item_a TEXT NOT NULL,
        item_b TEXT NOT NULL,
        shared_4grams INTEGER NOT NULL,
        PRIMARY KEY(item_a, item_b)
    );
    CREATE TABLE parallel_families(
        item TEXT PRIMARY KEY,
        family_id INTEGER NOT NULL,
        family_label TEXT NOT NULL,
        shared_4grams INTEGER NOT NULL,
        cluster_size INTEGER NOT NULL,
        split_role TEXT NOT NULL
    );
    """)

    rows = db.execute("""
        SELECT l.item, m.line, m.code, m.status
        FROM marks m JOIN lines l ON m.line = l.id
        WHERE l.edition = 'ceipp'
        ORDER BY m.line, m.seq
    """).fetchall()
    if not rows:
        return

    lines: dict[tuple[str, str], list[int | None]] = collections.defaultdict(list)
    items: set[str] = set()
    for item, line_id, code, status in rows:
        items.add(item)
        valid = code if (status == 'numbered' and code is not None and code not in (0, 999)) else None
        lines[(item, line_id)].append(valid)

    ngrams: dict[tuple[int, int, int, int], set[str]] = collections.defaultdict(set)
    for (item, _), seq in lines.items():
        for i in range(len(seq) - 3):
            w = (seq[i], seq[i + 1], seq[i + 2], seq[i + 3])
            if None not in w:
                ngrams[w].add(item)

    pair_counts: collections.Counter[tuple[str, str]] = collections.Counter()
    item_shared: collections.Counter[str] = collections.Counter()
    for w, obj_set in ngrams.items():
        if len(obj_set) > 1:
            ordered = sorted(obj_set)
            for obj in ordered:
                item_shared[obj] += 1
            for i in range(len(ordered)):
                for j in range(i + 1, len(ordered)):
                    pair_counts[(ordered[i], ordered[j])] += 1

    db.executemany(
        'INSERT INTO parallel_edges VALUES (?,?,?)',
        [(a, b, c) for (a, b), c in sorted(pair_counts.items())],
    )

    adj: dict[str, set[str]] = collections.defaultdict(set)
    for (a, b), c in pair_counts.items():
        if c >= min_shared_4grams:
            adj[a].add(b)
            adj[b].add(a)

    seen: set[str] = set()
    components: list[list[str]] = []
    for item in sorted(items):
        if item in seen:
            continue
        comp: list[str] = []
        queue = [item]
        seen.add(item)
        while queue:
            u = queue.pop()
            comp.append(u)
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    queue.append(v)
        components.append(sorted(comp))

    # Multi-object families first (largest first), then isolated objects alphabetically.
    components.sort(key=lambda c: (-len(c), c[0]))
    family_rows = []
    for fid, comp in enumerate(components, 1):
        size = len(comp)
        label = f'cluster_{fid:02d}' if size > 1 else f'isolated_{comp[0]}'
        role = 'shared_parallel_cluster' if size > 1 else 'isolated_holdout_safe'
        for item in comp:
            family_rows.append((item, fid, label, item_shared[item], size, role))

    db.executemany(
        'INSERT INTO parallel_families VALUES (?,?,?,?,?,?)',
        family_rows,
    )


def install_views(db: sqlite3.Connection) -> None:
    """Create read-only analytical views for shifted rrtop joins and cross-edition consensus."""
    db.executescript("""
    DROP VIEW IF EXISTS rrtop_shifted_edges;
    CREATE VIEW rrtop_shifted_edges AS
    SELECT
        m.id,
        m.line,
        l.item,
        m.seq,
        m.unit,
        m.part,
        m.raw,
        m.code,
        m.status,
        CASE WHEN m.part > 1 THEN 1 ELSE 0 END AS raw_joined_prev,
        CASE
            WHEN nxt.id IS NULL THEN NULL
            WHEN nxt.part > 1 THEN 1
            ELSE 0
        END AS shifted_joined_prev
    FROM marks m
    JOIN lines l ON l.id = m.line
    LEFT JOIN marks nxt ON nxt.line = m.line AND nxt.seq = m.seq + 1
    WHERE l.edition = 'rrtop';

    DROP VIEW IF EXISTS edition_consensus;
    CREATE VIEW edition_consensus AS
    SELECT
        c.id AS ceipp_id,
        l.item,
        c.line,
        c.seq,
        c.unit,
        c.part,
        c.raw AS ceipp_raw,
        c.code AS ceipp_code,
        c.status AS ceipp_status,
        mb.code AS barthel_code,
        mf.code AS fischer_code,
        mr.code AS rongopy_code,
        mt.code AS rrtop_code,
        (CASE WHEN ab.target IS NOT NULL THEN 1 ELSE 0 END
         + CASE WHEN af.target IS NOT NULL THEN 1 ELSE 0 END
         + CASE WHEN ar.target IS NOT NULL THEN 1 ELSE 0 END
         + CASE WHEN at.target IS NOT NULL THEN 1 ELSE 0 END) AS anchor_count,
        CASE
            WHEN (mb.code IS NOT NULL AND mb.code <> c.code)
              OR (mf.code IS NOT NULL AND mf.code <> c.code)
              OR (mr.code IS NOT NULL AND mr.code <> c.code)
              OR (mt.code IS NOT NULL AND mt.code <> c.code)
            THEN 1 ELSE 0
        END AS has_code_divergence
    FROM marks c
    JOIN lines l ON l.id = c.line
    LEFT JOIN anchors ab ON ab.ceipp = c.id AND ab.edition = 'barthel'
    LEFT JOIN marks mb ON mb.id = ab.target
    LEFT JOIN anchors af ON af.ceipp = c.id AND af.edition = 'fischer'
    LEFT JOIN marks mf ON mf.id = af.target
    LEFT JOIN anchors ar ON ar.ceipp = c.id AND ar.edition = 'rongopy'
    LEFT JOIN marks mr ON mr.id = ar.target
    LEFT JOIN anchors at ON at.ceipp = c.id AND at.edition = 'rrtop'
    LEFT JOIN marks mt ON mt.id = at.target
    WHERE l.edition = 'ceipp';
    """)


def install(db: sqlite3.Connection, api: dict | None = None) -> None:
    install_catalog(db, api)
    install_parallel_families(db)
    install_views(db)
