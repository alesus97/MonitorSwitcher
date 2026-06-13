from __future__ import annotations


def normalize_target(value: str) -> str:
    fixes = {
        'Primayr': 'Primary',
        'primary': 'Primary',
        'PRIMARY': 'Primary',
        'secondary': 'Secondary',
        'SECONDARY': 'Secondary',
    }
    value = (value or '').strip()
    return fixes.get(value, value)


def build_target_string(dual: bool, t1: str, t2: str) -> str:
    t1 = normalize_target(t1)
    t2 = normalize_target(t2)

    if dual:
        joined = ';'.join(x for x in (t1, t2) if x)
        return joined or 'Primary;Secondary'

    return t1 or 'Primary'
