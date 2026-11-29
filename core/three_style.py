"""One vocabulary for the case editor, Playground, and recall trainer."""
from core import corner_cases, edge_cases


def family(name):
    return {'corners': corner_cases, 'edges': edge_cases}[name]


def family_name(key):
    # Case IDs are disjoint even when the scheme assigns identical memo letters.
    return 'edges' if len(key.partition(':')[0]) == 2 else 'corners'


def for_case(key):
    return family(family_name(key))


def cases(kind):
    return edge_cases.edge_cases() if kind == 'edges' else corner_cases.corner_cases()


def case_letters(case, scheme):
    stickers = getattr(scheme, family_name(case.id)).stickers if scheme else {}
    return ''.join((stickers.get(s) if stickers.get(s) not in (None, '', 'BUFFER') else '?')
                   for s in (case.first, case.second))
