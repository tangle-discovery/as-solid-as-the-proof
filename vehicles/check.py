#!/usr/bin/env python3
"""Check a vehicle file before you build it.   python3 vehicles/check.py vehicles/my-rocket.json
With no file named, it checks every vehicle in this folder. Python standard library only.
An ERROR means the page would break or would claim more than the file shows. A NOTE is worth a look.
Ends with 0 if there are no errors, 1 if there are."""
import sys, json, math, re, difflib, pathlib, datetime as dt

ASPECTS = ('exists', 'count', 'shape', 'position', 'material')
DRAWN = ('exists', 'shape', 'position')            # the worst of these three decides how a part is drawn
KINDS = ('photo', 'statement', 'filing', 'report', 'measurement')
NEED = {'lathe': ('profile',), 'cyl': ('r', 'h'), 'box': ('size',), 'prism': ('points', 'h'), 'mesh': ('name',), 'strut': ('from', 'to', 'r')}
FINISH = 'steel steel2 dome tube dark fin bell power flap tile unk sat sat2 concrete steelwork tower arm white black gold red'.split()
TOP_NEED = ('id', 'name', 'tagline', 'disclaimer', 'start', 'height_m', 'parts')
TOP_MAY = ('flight', 'numbers', 'steps', 'meshes', 'measured', 'tiles', 'critical_path', 'flight_shape', 'launch', 'launch_words', 'launch_url', 'record_seconds', 'grade_words', 'cutaway', 'frontier')
PART_NEED = ('id', 'name', 'grades', 'appears', 'appears_basis', 'shapes')
PART_MAY = ('count', 'why', 'material', 'proof', 'settle', 'alt', 'finish', 'step', 'process', 'mass', 'located_by', 'held_by', 'access', 'buy', 'from_render')
SHAPE_MAY = ('type', 'at', 'rot', 'ring', 'finish', 'skin', 'draw', 'on', 'appears', 'step', 'id', 'seg', 'seam')
STEP_MAY = ('id', 'name', 'start', 'end', 'grade', 'guessed', 'source', 'url', 'key')


class Report:
    def __init__(self): self.errors, self.notes = [], []
    def err(self, where, what): self.errors.append(f'{where}: {what}')
    def note(self, where, what): self.notes.append(f'{where}: {what}')


def num(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
def nums(x, n): return isinstance(x, list) and len(x) == n and all(num(a) for a in x)
def show(x): s = json.dumps(x, ensure_ascii=False); return s if len(s) < 60 else s[:57] + '...'


def day(x):
    """A real calendar day written YYYY-MM-DD, or None."""
    if not isinstance(x, str) or not re.fullmatch(r'\d{4}-\d\d-\d\d', x): return None
    try: return dt.date.fromisoformat(x)
    except ValueError: return None


def keys(R, where, d, need, may):
    for k in need:
        if k not in d: R.err(where, f'"{k}" is missing. Add it.')
    for k in d:
        if k not in need and k not in may:
            near = difflib.get_close_matches(k, need + may, 1)
            R.note(where, f'"{k}" is not a field the page reads.' + (f' Did you mean "{near[0]}"?' if near else ''))


def text(R, where, d, *names):
    for k in names:
        if k in d and not (isinstance(d[k], str) and d[k].strip()): R.err(where, f'"{k}" must be text in quotes, not {show(d[k])}.')


def check_shape(R, where, s, meshes):
    """Checks one shape. Returns (lowest z, highest z), or None if that cannot be told."""
    if not isinstance(s, dict): R.err(where, 'must be an object like {"type": "cyl", "r": 1, "h": 5}.'); return None
    t = s.get('type')
    if not isinstance(t, str) or t not in NEED: R.err(where, f'"type" is {show(t)}. Use one of: {", ".join(NEED)}.'); return None
    keys(R, where, s, ('type',) + NEED[t], SHAPE_MAY)
    if any(k not in s for k in NEED[t]): return None
    bad = len(R.errors); pts = []
    if t == 'lathe':
        p = s['profile']
        if not isinstance(p, list) or len(p) < 2 or not all(nums(q, 2) for q in p):
            R.err(where, '"profile" must be a list of at least two [radius, height] pairs, in metres.')
        elif any(q[0] < 0 for q in p): R.err(where, '"profile" has a negative radius. The first number of each pair is the distance from the axis.')
        else:
            if all(q[0] == 0 for q in p): R.err(where, 'every radius in "profile" is 0, so nothing would be drawn.')
            pts = [(q[0], 0, q[1]) for q in p] + [(-q[0], 0, q[1]) for q in p] + [(0, q[0], q[1]) for q in p] + [(0, -q[0], q[1]) for q in p]
    elif t == 'cyl':
        for k in ('r', 'h'):
            if not num(s[k]) or s[k] <= 0: R.err(where, f'"{k}" must be a number of metres above 0, not {show(s[k])}.')
        if len(R.errors) == bad: pts = [(x, y, z) for x in (-s['r'], s['r']) for y in (-s['r'], s['r']) for z in (0, s['h'])]
    elif t == 'box':
        if not nums(s['size'], 3) or min(s['size']) <= 0: R.err(where, '"size" must be three numbers above 0: [x, y, z] in metres.')
        else: a, b, c = [v / 2 for v in s['size']]; pts = [(x, y, z) for x in (-a, a) for y in (-b, b) for z in (-c, c)]
    elif t == 'prism':
        p = s['points']
        if not num(s['h']) or s['h'] <= 0: R.err(where, f'"h" must be a number of metres above 0, not {show(s["h"])}.')
        if not isinstance(p, list) or len(p) < 3 or not all(nums(q, 2) for q in p): R.err(where, '"points" must be a list of at least three [x, y] corners, in metres.')
        elif len(R.errors) == bad:
            turn = [(p[i - 1][0] - p[i - 2][0]) * (p[i][1] - p[i - 1][1]) - (p[i - 1][1] - p[i - 2][1]) * (p[i][0] - p[i - 1][0]) for i in range(len(p))]
            if max(map(abs, turn)) <= 1e-9: R.err(where, 'all "points" lie on one line, so nothing would be drawn.')
            pts = [(q[0], q[1], z) for q in p for z in (0, s['h'])]
    elif t == 'strut':
        if not nums(s['from'], 3) or not nums(s['to'], 3) or s['from'] == s['to']: R.err(where, '"from" and "to" must be two different points, each [x, y, z] in metres.')
        elif not num(s['r']) or s['r'] <= 0: R.err(where, '"r" must be the bar\'s radius in metres, above 0.')
        else: pts = [tuple(s['from']), tuple(s['to'])]
    elif t == 'mesh' and meshes is not None and s['name'] not in meshes:
        near = difflib.get_close_matches(str(s['name']), list(meshes), 1)
        R.err(where, f'mesh {show(s["name"])} is not in the mesh file.' + (f' Did you mean "{near[0]}"?' if near else '') + ' If you have no mesh file, use lathe, cyl, box, prism or strut.')
    if 'seg' in s and not (isinstance(s['seg'], int) and 3 <= s['seg'] <= 256): R.err(where, '"seg" is the number of sides round a circle: a whole number from 3 to 256.')
    for k in ('at', 'rot'):
        if k in s and not nums(s[k], 3): R.err(where, f'"{k}" must be three numbers, ' + ('[x, y, z] in metres.' if k == 'at' else '[about x, about y, about z] in degrees.'))
    if 'ring' in s:
        r = s['ring']
        if not isinstance(r, dict) or not isinstance(r.get('n'), int) or isinstance(r.get('n'), bool) or r['n'] < 1 or not num(r.get('r')) or not num(r.get('start_deg', 0)):
            R.err(where, '"ring" must look like {"n": 4, "r": 3.5, "start_deg": 45}: how many copies, distance from the axis, angle of the first.')
    if s.get('draw', 'A') not in list('ABCD'): R.err(where, f'"draw" must be A, B, C or D, not {show(s["draw"])}.')
    if 'finish' in s and s['finish'] not in FINISH: R.note(where, f'finish {show(s["finish"])} is not known, so it will look like plain steel. Known: {", ".join(FINISH)}.')
    if len(R.errors) > bad or not pts or s.get('on') == 'ground': return None
    a, b = [math.radians(v) for v in s.get('rot', [0, 0, 0])[:2]]; c = math.radians(s.get('rot', [0, 0, 0])[2]); z = []
    for x, y, h in pts:                                # height after turning about z, then y, then x
        x, y = x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)
        x, h = x * math.cos(b) + h * math.sin(b), -x * math.sin(b) + h * math.cos(b)
        z.append(y * math.sin(a) + h * math.cos(a) + s.get('at', [0, 0, 0])[2])
    return min(z), max(z)


def check_proof(R, where, proof, grades):
    if not isinstance(proof, list): R.err(where, '"proof" must be a list. Use [] if you have none.'); return
    have = set()
    for i, x in enumerate(proof):
        w = f'{where}, proof {i + 1}'
        if not isinstance(x, dict): R.err(w, 'must be an object with "for", "kind", "title", "url", "date" and "says".'); continue
        if x.get('for') not in ASPECTS: R.err(w, f'"for" is {show(x.get("for"))}. It says what this source proves: {", ".join(ASPECTS)}.')
        if x.get('kind') not in KINDS: R.note(w, f'"kind" is {show(x.get("kind"))}. Better one of: {", ".join(KINDS)}.')
        u = x.get('url')
        if not isinstance(u, str) or not re.match(r'https?://[^\s/]+\.[^\s/]+', u): R.err(w, f'"url" must be a full web link starting with https://, not {show(u)}.')
        elif isinstance(x.get('for'), str): have.add(x['for'])
        if not x.get('title') or not x.get('says'): R.note(w, 'give it a "title" and say in "says" what the source shows, so a reader need not hunt for it.')
        d = x.get('date')
        if d is not None and not (isinstance(d, str) and re.fullmatch(r'\d{4}(-\d\d(-\d\d)?)?', d)): R.err(w, f'"date" must be YYYY, YYYY-MM or YYYY-MM-DD, or null, not {show(d)}.')
    for k in ASPECTS:
        if grades.get(k) in ('A', 'B') and k not in have:
            R.err(where, f'"{k}" is graded {grades[k]} but nothing in "proof" is for "{k}". Add the source, or lower the grade to C (inferred) or D (unknown).')


def check(path):
    R = Report(); path = pathlib.Path(path)
    def pairs(p):
        d = {}
        for k, x in p:
            if k in d: R.note('file', f'"{k}" is written twice in one object. Only the last one counts.')
            d[k] = x
        return d
    try: v = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=pairs)
    except OSError as e: R.err('file', f'cannot be opened ({e.strerror}). Check the path.'); return R
    except UnicodeDecodeError: R.err('file', 'is not UTF-8 text. Save it again as UTF-8.'); return R
    except json.JSONDecodeError as e:
        line = (e.doc.splitlines() or [''])[min(e.lineno, len(e.doc.splitlines()) or 1) - 1].strip()[:70]
        R.err(f'line {e.lineno}', f'this is not valid JSON ({e.msg}). Look at or just before: {line}  Common causes: a missing or extra comma, or single quotes.'); return R
    if not isinstance(v, dict): R.err('file', 'must be one object: { "id": ..., "parts": [...] }.'); return R
    keys(R, 'file', v, TOP_NEED, TOP_MAY); text(R, 'file', v, 'id', 'name', 'tagline', 'disclaimer')
    if isinstance(v.get('id'), str) and v['id'] != path.stem: R.note('file', f'"id" is "{v["id"]}" but the file is called {path.name}. Use the same word for both.')
    start = day(v.get('start')); launch = None
    if 'start' in v and not start: R.err('file', f'"start" must be a real date written YYYY-MM-DD, not {show(v["start"])}.')
    if 'launch' in v:
        try: launch = dt.datetime.fromisoformat(v['launch'].replace('Z', '+00:00')); assert 'T' in v['launch']
        except Exception: launch = None; R.err('file', f'"launch" must be a time like 1969-07-16T13:32:00Z, not {show(v["launch"])}.')
        if launch and not launch.tzinfo: R.err('file', '"launch" has no time zone. Add Z at the end if it is in UTC.')
    if start and launch and launch.date() < start: R.err('file', f'"launch" ({launch.date()}) is before "start" ({start}).')
    H = v.get('height_m')
    if 'height_m' in v and (not num(H) or H <= 0): R.err('file', f'"height_m" must be the height in metres, a number above 0, not {show(H)}.'); H = None

    def side(k, want):
        x = v.get(k)
        if not isinstance(x, str): return x
        f = path.parent / x
        if not f.is_file(): R.err('file', f'"{k}" points to {x}, which is not there. The path starts from the folder of the vehicle file. {want}'); return None
        try: return json.loads(f.read_text(encoding='utf-8'))
        except ValueError as e: R.err(f'{k} file {x}', f'is not valid JSON ({e}).')
    fl = side('flight', 'If you have no computed flight, write "flight": null.')
    if fl is not None and not (isinstance(fl, dict) and isinstance(fl.get('t_s'), list)):
        R.err('file', '"flight" must be null, or the path in quotes of a flight file that has a "t_s" list of times. null is fine: the page ends at launch day.')
    lib = side('meshes', 'Leave "meshes" out if you only use lathe, cyl, box and prism.'); meshes = lib.get('meshes', {}) if isinstance(lib, dict) else {} if 'meshes' not in v else None
    N = side('numbers', 'Leave "numbers" out if you have none.')
    if isinstance(v.get('numbers'), list):
        for i, t in enumerate(N):
            w = f'numbers table {i + 1}'
            if not isinstance(t, dict): R.err(w, 'must be an object with "title", "text", "columns" and "rows".'); continue
            keys(R, w, t, ('title', 'columns', 'rows'), ('text',)); c, r = t.get('columns'), t.get('rows')
            if isinstance(c, list) and isinstance(r, list):
                for j, q in enumerate(r):
                    if not isinstance(q, list) or len(q) != len(c): R.err(w, f'row {j + 1} has {len(q) if isinstance(q, list) else "no"} cells but there are {len(c)} columns.')
            elif 'columns' in t and 'rows' in t: R.err(w, '"columns" and "rows" must both be lists.')
    elif N is not None and not isinstance(v.get('numbers'), str): R.err('file', '"numbers" must be a list of tables.')

    sid = set(); S = v.get('steps', [])
    if not isinstance(S, list): R.err('file', '"steps" must be a list.'); S = []
    for i, s in enumerate(S):
        w = f'step {i + 1}'
        if not isinstance(s, dict): R.err(w, 'must be an object.'); continue
        w = f'step "{s.get("id", i + 1)}"'; keys(R, w, s, ('id', 'name', 'start'), STEP_MAY); text(R, w, s, 'id', 'name')
        if str(s.get('id')) in sid: R.err(w, 'this id is used by another step. Give each its own.')
        sid.add(str(s.get('id')))
        for k in ('start', 'end'):
            if s.get(k) is not None and not day(s[k]): R.err(w, f'"{k}" must be a real date written YYYY-MM-DD, not {show(s[k])}.')
        if day(s.get('start')) and day(s.get('end')) and day(s['end']) < day(s['start']): R.err(w, '"end" is before "start".')
        if s.get('grade') is not None and s['grade'] not in list('ABCD'): R.err(w, f'"grade" must be A, B, C or D, not {show(s["grade"])}.')

    P = v.get('parts'); seen = set(); lo, hi = [], []
    if 'parts' in v and (not isinstance(P, list) or not P): R.err('file', '"parts" must be a list with at least one part.')
    P = P if isinstance(P, list) else []

    def appears(w, x):
        d = day(x)
        if not d: R.err(w, f'"appears" must be a real date written YYYY-MM-DD, not {show(x)}.')
        elif start and d < start: R.err(w, f'"appears" ({d}) is before the vehicle\'s "start" ({start}). Move one of them.')
        elif launch and d > launch.date(): R.err(w, f'"appears" ({d}) is after launch ({launch.date()}), so it would never be seen.')

    for i, p in enumerate(P):
        w = f'part {i + 1}'
        if not isinstance(p, dict): R.err(w, 'must be an object.'); continue
        w = f'part "{p.get("id", i + 1)}"'
        shapes = p.get('shapes'); own = isinstance(shapes, list) and all(isinstance(s, dict) and 'appears' in s for s in shapes)   # every shape has its own date, or there are none
        keys(R, w, p, tuple(k for k in PART_NEED if not (own and k in ('appears', 'appears_basis'))), PART_MAY + ('appears', 'appears_basis'))
        text(R, w, p, 'id', 'name')
        if isinstance(p.get('id'), str):
            if p['id'] in seen: R.err(w, 'this id is used by another part. Give each its own.')
            seen.add(p['id'])
        if 'count' in p and isinstance(p['count'], (list, dict, bool)): R.err(w, '"count" must be a number or a word such as "many".')
        g = p.get('grades')
        if 'grades' in p and not isinstance(g, dict): R.err(w, '"grades" must be an object such as {"exists": "A", "count": "A", "shape": "B", "position": "C", "material": "D"}.')
        g = g if isinstance(g, dict) else {}
        if g:
            for k in ASPECTS:
                if k not in g: R.err(w, f'"grades" has no "{k}". Write "D" if it is not known.')
                elif g[k] not in list('ABCD'): R.err(w, f'grade "{k}" is {show(g[k])}. Use A (official), B (measured from a photo or drawing), C (inferred) or D (unknown).')
            for k in g:
                if k not in ASPECTS: R.note(w, f'"{k}" in "grades" is not one of {", ".join(ASPECTS)}.')
        check_proof(R, w, p.get('proof', []), g)
        if any(g.get(k) in ('C', 'D') for k in DRAWN) and not p.get('settle'): R.err(w, 'part of it is only inferred or unknown, so add "settle": one plain sentence naming the evidence that would settle it.')
        if 'appears' in p: appears(w, p['appears'])
        if 'appears_basis' in p and p['appears_basis'] not in ('reported', 'assumed'): R.err(w, f'"appears_basis" must be "reported" (a source gives the date) or "assumed", not {show(p["appears_basis"])}.')
        if 'finish' in p and p['finish'] not in FINISH: R.note(w, f'finish {show(p["finish"])} is not known, so it will look like plain steel.')
        for o in [p] + (shapes if isinstance(shapes, list) else []):
            if isinstance(o, dict) and o.get('step') is not None and str(o['step']) not in sid: R.err(w, f'"step" is {show(o["step"])}, but no entry in "steps" has that id.')
        if 'shapes' in p and not isinstance(shapes, list): R.err(w, '"shapes" must be a list. Use [] for a part you list but do not draw.'); continue
        for j, s in enumerate(shapes or []):
            z = check_shape(R, f'{w}, shape {j + 1}', s, meshes)
            if isinstance(s, dict) and 'appears' in s: appears(f'{w}, shape {j + 1}', s['appears'])
            if z: lo.append((z[0], w)); hi.append((z[1], w))
    if H and hi:
        a, b = min(lo), max(hi)
        if b[0] > H * 1.02: R.note(b[1], f'reaches {b[0]:.1f} m, above "height_m" ({H} m). Are the units metres?')
        if a[0] < -H * .02: R.note(a[1], f'goes down to {a[0]:.1f} m. Height 0 should be the bottom of the engines.')
        if meshes == {} and b[0] < H * .98: R.note('file', f'the highest shape reaches {b[0]:.1f} m but "height_m" is {H}. Is something missing at the top?')
    R.parts = len(P); R.shapes = sum(len(p['shapes']) for p in P if isinstance(p, dict) and isinstance(p.get('shapes'), list))
    return R


def main():
    a = sys.argv[1:]
    if a and a[0] in ('-h', '--help'): print(__doc__); return 0
    here = pathlib.Path(__file__).resolve().parent; files = a or sorted(f for f in here.glob('*.json') if not f.name.endswith('.meshes.json')); bad = 0
    for f in files:
        R = check(f); n = pathlib.Path(f).name; bad += bool(R.errors)
        for t, l in (('ERROR', R.errors), ('note', R.notes)):
            for m in l[:40]: print(f'{t}  {m}')
            if len(l) > 40: print(f'{t}  ... and {len(l) - 40} more like these')
        if R.errors: print(f'{n}: {len(R.errors)} to fix, {len(R.notes)} to look at.\n')
        else: print(f'{n}: good. {R.parts} parts, {R.shapes} shapes, {len(R.notes)} to look at. Next: python3 make.py {f if a else "vehicles/" + n}\n')
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main())
