"""Compare observed picture and sound onsets, in seconds, with authored cues."""
import json
import sys
from pathlib import Path
from videoart.events import events, number, sound_time


def audit(plan, observed, fps):
    if not number(fps) or fps <= 0:
        raise ValueError("Invalid FPS")
    errors = []
    for e in events(plan):
        key = e['id']
        sample = observed.get(key, {})
        t = sample.get('picture')
        if not number(t) or not 0 <= t < plan['duration'] or abs(t-e['at']) > 1/fps + 1e-8:
            errors.append(key + ': missing or shifted picture')
            continue
        if e['sound'] == 'N/A':
            continue
        a = sample.get('sound')
        if not number(a) or not 0 <= a < plan['duration']:
            errors.append(key + ': missing sound')
        else:
            drift = (a-t)-(sound_time(e)-e['at'])
            if abs(drift) > 1/fps + 1e-8:
                errors.append(f'{key}: sound drift {drift*1000:+.1f} ms')
    return errors


if __name__ == '__main__':
    root = Path(sys.argv[1])
    p = json.loads((root/'MotionPlan.json').read_text())
    report = json.loads((root/'Observed.json').read_text())
    errors = audit(p['timeline'], report['events'], report['fps'])
    if errors:
        raise SystemExit('\n'.join(errors))
    print('Observed timings within one frame. Review ambience and motion separately.')
