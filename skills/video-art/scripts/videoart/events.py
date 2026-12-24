"""One absolute timeline. No mutable playback cursor or audio synthesis."""
from math import isfinite


def number(x):
    return type(x) in (int, float) and isfinite(x)


def validate(plan, actors, folder):
    end = plan['duration']
    if not number(end) or end <= 0:
        raise ValueError("Invalid duration")
    bank = plan['bank']
    for key, entry in bank.items():
        if not key or not entry['lock'].strip() or not entry['source'].strip():
            raise ValueError("Describe source and continuity lock for " + key)
        if 'file' in entry and not (folder / entry['file']).is_file():
            raise ValueError("Missing reference " + key)
    ids, cursor = set(), 0
    for shot in plan['shots']:
        stop = shot['end']
        if not number(stop) or not cursor < stop <= end:
            raise ValueError("Invalid cut")
        if not shot['refs'] or set(shot['refs']) - bank.keys():
            raise ValueError("Missing bank reference")
        for field in ('action', 'ambience', 'music'):
            if not shot[field].strip():
                raise ValueError("Describe " + field + " or use N/A")
        for e in shot['events']:
            if not e['id'] or e['id'] in ids:
                raise ValueError("Invalid event ID")
            ids.add(e['id'])
            if e.get('actor') is not None and e['actor'] not in actors:
                raise ValueError("Unknown actor")
            if not number(e['at']) or not cursor <= e['at'] < stop:
                raise ValueError("Event outside shot")
            if not e['effects'] or not isinstance(e['effects'], list) or not e['anchor']:
                raise ValueError("Set contact anchor and effects")
            if not e['sound'].strip():
                raise ValueError("Use N/A for silent events")
            if e['sound'] != 'N/A' and not 0 <= sound_time(e) < end:
                raise ValueError("Audio cue outside film")
        cursor = stop
    if cursor != end:
        raise ValueError("Shots must cover film")


def sound_time(e):
    delay = e.get('delay_ms', 0)
    if not number(delay):
        raise ValueError("Invalid sound offset")
    return e['at'] + delay / 1000


def events(plan):
    return sorted((e for s in plan['shots'] for e in s['events']), key=lambda e:e['at'])


def active(track, t, lifetime):
    """Yield contact and elapsed seconds, including trails across cuts."""
    for e in track:
        age = t - e['at']
        if 0 <= age < lifetime:
            yield e, age


def cues(track):
    return sorted((sound_time(e), e['id'], e['sound']) for e in track if e['sound'] != 'N/A')
