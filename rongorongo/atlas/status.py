"""Keep occurrence-level uncertainty on every numbered component."""


def classify(key, raw, code, extra):
    state=('gap' if raw.startswith('(') else 'unknown' if code in (None,0)
           else 'divider' if code==999 and key.startswith('ceipp/I') else
           'flagged' if '?' in raw or '!' in raw else 'numbered')
    if state == 'numbered' and key.startswith('rrtop/') and 'uncertain' in (extra or {}).get('modifiers', []):
        return 'flagged'
    return state
