"""Offline: StructuralCollapse SC.dropFree for every wooden utility pole whose foot is removed, old vs new rules
(new: pole hangers hold nothing, ground cover is nothing to stand on, lamp heads linked to the pole by the
(+d,+d) screen offset, a fence holds no pole piece). Input: cols.tsv (x y z then name:code, code F floor, V ground cover, o overlay, x other)."""
import re
import sys
from collections import Counter, defaultdict

WIRE = re.compile(r"appliances_com_01_(9[6-9]|1[0-2][0-9]|13[0-5]|14[3-7])$|electricity_pylon_")
SQ = {}
for line in open(sys.argv[1], encoding='utf-8'):
    a = line.rstrip('\n').split('\t')
    x, y, z = int(a[0]), int(a[1]), int(a[2])
    SQ[(x, y, z)] = [tuple(t.rsplit(':', 1)) for t in a[3:]]


def idx(n):
    m = re.match(r"appliances_com_01_(\d+)$", n)
    return int(m.group(1)) if m else None


def is_pole(n):
    i = idx(n); return i is not None and 88 <= i <= 95


def is_lamp(n):
    i = idx(n); return i is not None and 136 <= i <= 141


def is_hanger(n):
    i = idx(n); return i is not None and (136 <= i <= 141 or i in (166, 167))


def sheet(n): return re.sub(r"_\d+$", "", n)


def objs(k, removed):
    return [o for o in SQ.get(k, []) if (k, o[0]) not in removed]


def free_pieces(k, sheets, removed):
    return [n for n, c in objs(k, removed) if c == 'x' and not WIRE.match(n) and (sheets is None or sheet(n) in sheets)]


def stands_on(x, y, z, removed, new, pole=False):
    for n, c in objs((x, y, z - 1), removed):
        if c in ('F', 'o'):
            continue
        if new and (c == 'V' or is_hanger(n) or (pole and n.startswith('fencing_'))):
            continue
        return True
    return False


def has_floor(k, removed): return any(c == 'F' for n, c in objs(k, removed))


def links(q, removed):
    x, y, z = q
    out = []
    if any(is_pole(n) for n, c in objs(q, removed)):
        for d in range(1, 4):
            for dz in range(3):
                if any(is_lamp(n) for n, c in objs((x + d, y + d, z + dz), removed)): out.append((x + d, y + d, z + dz))
    if any(is_lamp(n) for n, c in objs(q, removed)):
        for d in range(1, 4):
            for dz in range(3):
                if z - dz >= 0 and any(is_pole(n) for n, c in objs((x - d, y - d, z - dz), removed)): out.append((x - d, y - d, z - dz))
    return out


def drop_free(seed, removed, new):
    sp = free_pieces(seed, None, removed)
    if not sp: return None
    sheets = {sheet(n) for n in sp}
    members, seen, queue = [], {seed}, [seed]
    while queue:
        q = queue.pop(0); members.append(q)
        cand = [(q[0] + dx, q[1] + dy, q[2] + dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)]
        if new: cand += links(q, removed)
        for c in cand:
            if c[2] >= 0 and c not in seen:
                seen.add(c)
                if free_pieces(c, sheets, removed): queue.append(c)
    mem = set(members)
    hanging = {}
    if new:
        for m in members:
            hanging[m] = all(is_hanger(n) for n in free_pieces(m, sheets, removed))
        if all(hanging.values()): hanging = {}
    drop = None
    for m in members:
        x, y, z = m
        fall = 0
        if z >= 1 and not has_floor(m, removed):
            fall = z
            pole = any(is_pole(n) for n, c in objs(m, removed))
            for zb in range(z - 1, -1, -1):
                if (x, y, zb) not in mem:
                    if stands_on(x, y, zb + 1, removed, new, pole): fall = z - zb - 1; break
                    if has_floor((x, y, zb), removed): fall = z - zb; break
        if not hanging.get(m):
            drop = fall if drop is None else min(drop, fall)
            if drop == 0: return ('held', members, m)
    if drop is None: return ('held', members, None)
    moving = [m for m in members if m[2] - drop >= 0]
    return ('drop', moving, drop)


feet = [(k, n) for k, ol in SQ.items() for n, c in ol if k[2] == 0 and idx(n) in (88, 94)]
res = Counter()
ex = defaultdict(list)
lamp_left = Counter()
for k, n in feet:
    removed = {(k, n)}
    x, y, _ = k
    # lamp heads that belong to this pole (same column z1..2 or the offset link)
    lamps = set()
    for z in (1, 2, 3):
        if any(is_lamp(m) for m, c in objs((x, y, z), removed)): lamps.add((x, y, z))
        for d in range(1, 4):
            for zz in (z, z + 1):
                if any(is_lamp(m) for m, c in objs((x + d, y + d, zz), removed)): lamps.add((x + d, y + d, zz))
    for new in (False, True):
        r = drop_free((x, y, 1), removed, new)
        if r is None: tag = 'no piece'
        elif r[0] == 'held':
            hold = r[2]
            why = '?'
            if hold is not None:
                below = [m for m, c in objs((hold[0], hold[1], hold[2] - 1), removed) if c not in ('F', 'o')]
                why = 'z0 member' if hold[2] == 0 else 'on ' + ','.join(sorted({sheet(b) + ('(V)' if c == 'V' else '') for b, c in objs((hold[0], hold[1], hold[2] - 1), removed) if c not in ('F', 'o')}))[:60]
            tag = 'held: ' + why
        else:
            tag = 'drop %d' % r[2]
        moved = set(r[1]) if r and r[0] == 'drop' else set()
        lampsLeft = len([l for l in lamps if l not in moved])
        key = ('new' if new else 'old', tag.split(':')[0] if tag.startswith('drop') else tag, 'lamp left' if lampsLeft else ('lamp moves' if lamps else 'no lamp'))
        res[key] += 1
        if len(ex[key]) < 3: ex[key].append('%d,%d' % (x, y))
for k in sorted(res): print(res[k], k, ex[k])
print('feet', len(feet))
