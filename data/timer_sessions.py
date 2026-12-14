"""Timer labels and scramble settings are independent of immutable history keys."""
from dataclasses import dataclass, replace

from core.messages import message

MODES = ('blind', 'corners_only', 'edges', 'corners', 'moves')
DEFAULTS = {'Session 1': (message('Session 1'), 'blind'),
            'Session 2': (message('edges only'), 'edges'),
            'Session 3': (message('corners only'), 'corners')}


def category(mode):
    return {'corners_only': 'corners', 'corners': 'corners', 'edges': 'edges'}.get(mode, 'all')


def default_session(key):
    label, mode = DEFAULTS.get(key, (key, 'blind'))
    return TimerSession(label, mode)


@dataclass(frozen=True)
class TimerSession:
    label: str
    mode: str
    filtered: bool = False
    filters: dict | None = None

    def to_dict(self):
        result = dict(label=str(self.label), mode=self.mode, filtered=self.filtered)
        if self.filters is not None:
            result['filters'] = {kind: dict(subsets=sorted(f.subsets), statuses=sorted(f.statuses),
                first=f.first, second=f.second, favorites=f.favorites) for kind, f in self.filters.items()}
        return result

    @staticmethod
    def from_dict(key, row):
        if not isinstance(row, dict):
            return default_session(key)
        base = default_session(key)
        label = row.get('label')
        if not isinstance(label, str) or not label.strip() or label == base.label:
            label = base.label
        mode = row.get('mode')
        config = TimerSession(label, mode if mode in MODES else base.mode, row.get('filtered') is True)
        if not isinstance(row.get('filters'), dict):
            return config
        from core import three_style
        from core.corner_trainer import STATUSES, TrainerFilters
        filters = {}
        for kind in ('corners', 'edges'):
            source = row['filters'].get(kind)
            if not isinstance(source, dict):
                return config
            family = three_style.family(kind)
            def selected(name, choices):
                values = source.get(name)
                return frozenset(v for v in choices if isinstance(values, list) and v in values)
            def target(name):
                return source[name] if source.get(name) in family.TARGETS else 'all'
            filters[kind] = TrainerFilters(selected('subsets', family.SUBSETS), target('first'),
                target('second'), selected('statuses', STATUSES), source.get('favorites') is True)
        return replace(config, filters=filters)
