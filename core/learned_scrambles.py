"""Generate a legal state from learned, directed library cases, then verify its actual solve."""
from functools import lru_cache

from core import three_style
from core.algorithms import inverse_moves, parse_algorithm, simplified_algorithm, simplify_moves
from core.corner_walkthrough import SOLVED, catalog_frame, corner_shot, plan_for_state
from core.focused_scrambles import MOVES, PURE_CYCLES, in_scramble_frame, inverse, solve_facelets, state_facelets
from core.messages import message
from core.three_style_setups import generate_cases
from core.tracer import simulate


def learned_keys(records, category='all'):
    """Memo letters depend on the scheme. Progress is keyed by oriented sticker IDs."""
    keys = []
    for key, record in records.items():
        if record.status != 'learned':
            continue
        first, sep, second = key.partition(':')
        kind = three_style.family_name(key)
        if sep and category in ('all', kind) and three_style.family(kind).valid_targets(first, second):
            keys.append(key)
    return tuple(sorted(keys))


def eligible_keys(records, category='all', case_filters=None):
    if case_filters is None:
        return learned_keys(records, category)
    from core.corner_trainer import matching_cases
    return tuple(case.id for kind in ('corners', 'edges') if category in ('all', kind)
                 for case in matching_cases(case_filters[kind], records, kind))


def training_context(scheme, records, category='all', *, allow_cycle_breaks=False, case_filters=None):
    """Only inputs that change the natural trace or the learned set invalidate a queue."""
    keys = eligible_keys(records, category, case_filters)
    if scheme is None:
        return (None, keys, allow_cycle_breaks)
    kinds = {three_style.family_name(k) for k in keys}
    settings = tuple((k, cat.buffer_sticker or cat.buffer_piece, tuple(cat.cycle_break_priority),
                      tuple(sorted(cat.cycle_break_stickers.items())), cat.orientation_memo)
                     for k in sorted(kinds) for cat in (getattr(scheme,k),))
    return (scheme.name, scheme.memo_up, scheme.memo_front, scheme.scramble_from_own_orientation,
            settings, keys, allow_cycle_breaks)


def _select(pool, count, rng, disjoint):
    shuffled = list(pool)
    rng.shuffle(shuffled)
    picked, used = [], set()
    for key in shuffled:
        targets = {frozenset(s) for s in key.split(':')}
        if disjoint and used & targets:
            continue
        picked.append(key)
        used.update(targets)
        if len(picked) == count:
            break
    return picked


def _state(choices, frames):
    state = SOLVED
    for kind, sequence in choices.items():
        buffer, back = frames[kind]
        for key in reversed(sequence):
            a,b = key.split(':')
            state = corner_shot(corner_shot(state, buffer, back[b]), buffer, back[a])
    return state


def _learned_solve(state, scheme, records, pools, allow_cycle_breaks):
    traced = {}
    for kind, pool in pools.items():
        plan = plan_for_state(state, scheme, records, kind)
        if (not plan.steps or plan.parity_target or plan.remaining_twists or
                (not allow_cycle_breaks and plan.trace_field('cycle_breaks')) or
                any(part.case_id not in pool for step in plan.steps for part in step.parts)):
            return None
        traced[kind] = tuple(part.case_id for step in plan.steps for part in step.parts)
    return traced


@lru_cache(maxsize=2)
def _face_starters(kind):
    # Even offline, emit normal outer face turns. These setups are independent
    # of the user's chosen algorithm, and also cover slice-heavy edge cases.
    family = three_style.family(kind)
    order = family.EDGE_STICKER_ORDER if kind=='edges' else family.CORNER_STICKER_ORDER
    pairs = [family.case_id(a, b) for a in family.TARGETS for b in family.TARGETS if family.valid_targets(a,b)]
    body = PURE_CYCLES[kind]
    return generate_cases(family.BUFFER, order, pairs, family.subset_for, (body, inverse(body)))


def _face_setup(choices, frames):
    moves = []
    for kind, sequence in choices.items():
        _, back = frames[kind]
        catalog = _face_starters(kind)
        for key in reversed(sequence):
            solution = simplified_algorithm(parse_algorithm(catalog[key].starter)).moves
            moves.extend(back[m[0]] + m[1:] for m in inverse_moves(solution))
    return ' '.join(simplify_moves(moves))


def generate_learned(category, rng, scheme, records, *, allow_cycle_breaks=False, case_filters=None, deck=None):
    if category not in ('corners','edges','all'):
        raise ValueError('Unknown piece type')
    if scheme is None:
        raise ValueError(message('Choose a letter scheme first.'))
    keys = eligible_keys(records, category, case_filters)
    if not keys:
        if case_filters is not None:
            raise ValueError(message('No cases match these filters. Change your filters or use a regular scramble.'))
        raise ValueError({
            'corners': message('Mark a corner case as Learned in 3-style algorithms first.'),
            'edges': message('Mark an edge case as Learned in 3-style algorithms first.'),
            'all': message('Mark a corner or edge case as Learned in 3-style algorithms first.'),
        }[category])
    unverified = (message('Could not verify a scramble with these case filters and this scheme.') if case_filters is not None
                  else message('Could not verify a learned-only scramble for this scheme.'))
    # Each activity owns its deck. Only the cases in a verified trace are
    # consumed; a cycle break can change the pairs we originally sampled.
    context = (scheme.name, category, keys, allow_cycle_breaks)
    if deck is None:
        deck = {}
    if deck.get('context') != context:
        deck.clear()
        deck['context'] = context
    pools, frames, counts, remaining = {}, {}, {}, {}
    for kind in ('corners','edges'):
        pool = tuple(k for k in keys if three_style.family_name(k)==kind)
        if not pool: continue
        cat = getattr(scheme,kind)
        buffer = cat.buffer_sticker or cat.buffer_piece
        frame = catalog_frame(buffer,kind)
        pools[kind] = pool
        frames[kind] = (buffer, {v:k for k,v in frame.stickers.items()})
        unseen, previous = deck.get(kind, (set(pool), ()))
        if not unseen:
            unseen = set(pool)
        remaining[kind] = unseen
        fresh = [k for k in pool if k in unseen and k not in previous]
        pools[kind] = fresh or [k for k in pool if k in unseen]
        counts[kind] = rng.randint(1, min(3 if kind=='corners' else 5, len(pools[kind])))

    # Overlaps can create secondary cycles. Accept them only when the user's
    # actual cycle-break order still uses learned cases. Disjoint pairs form
    # one buffer cycle per piece type and work even with a single learned case.
    for disjoint in ((False, True) if allow_cycle_breaks and any(n>1 for n in counts.values()) else (True,)):
        choices = {k:_select(p,counts[k],rng,disjoint) for k,p in pools.items()}
        state = _state(choices,frames)
        try:
            traced = _learned_solve(state,scheme,records,pools,allow_cycle_breaks)
            if traced and all(len(set(ids)) == len(ids) for ids in traced.values()):
                break
        except ValueError:
            if disjoint:
                raise
    else:
        raise ValueError(unverified)

    def checked(relative):
        source = in_scramble_frame(relative, scheme)
        if simulate(source, scheme.memo_up, scheme.memo_front, scheme.scramble_from_own_orientation) != state:
            return None
        for kind, ids in traced.items():
            deck[kind] = (remaining[kind].difference(ids), ids)
        return source
    try:
        solution = solve_facelets(state_facelets(state))
    except Exception:
        solution = None  # The bundled shortening solver is optional.
    if solution and all(m in MOVES for m in solution.split()):
        source = checked(inverse(solution))
        if source: return source
    source = checked(_face_setup(choices,frames))
    if source: return source
    raise ValueError(unverified)
