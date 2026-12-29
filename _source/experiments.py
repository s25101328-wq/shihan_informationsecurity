"""Three small, reproducible information-security experiments.  Everything else reads the output, stats.json.

  1. Avalanche effect   - flip one input bit, count how many digest bits change
  2. Birthday bound     - hash until two inputs collide, on digests cut to 16-28 bits
  3. Password storage   - time one guess against three ways of storing a password

Run:  python experiments.py            (experiments 1 and 2 are seeded and always give the same numbers;
                                        the timings of experiment 3 are kept from the first run)
      python experiments.py --retime   (measure experiment 3 again on this computer)
Only the Python standard library is needed.
"""
import hashlib, json, math, os, platform, random, statistics as st, sys, time
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'stats.json')
SEED = 20261223


def summary(x):
    return dict(n=len(x), mean=st.mean(x), sd=st.stdev(x), min=min(x), max=max(x))


# ------------------------------------------------------------------ 1. avalanche
def checksum32(b):
    """A simple non-cryptographic checksum: the sum of all bytes, modulo 2**32."""
    return (sum(b) % 2**32).to_bytes(4, 'big')


def avalanche(trials=5000):
    rng = random.Random(SEED)
    fns = {'checksum': (checksum32, 32), 'md5': (lambda b: hashlib.md5(b).digest(), 128),
           'sha256': (lambda b: hashlib.sha256(b).digest(), 256)}
    changed = {k: [] for k in fns}
    for _ in range(trials):
        m = bytearray(rng.randbytes(32))
        flipped = bytearray(m)
        bit = rng.randrange(256)
        flipped[bit // 8] ^= 1 << (bit % 8)
        for k, (fn, _bits) in fns.items():
            a, b = int.from_bytes(fn(bytes(m)), 'big'), int.from_bytes(fn(bytes(flipped)), 'big')
            changed[k].append((a ^ b).bit_count())
    res = {}
    for k, (_fn, bits) in fns.items():
        s = summary(changed[k])
        s.update(bits=bits, pct=100 * s['mean'] / bits, exp_sd=math.sqrt(bits) / 2)
        res[k] = s
    edges = list(range(98, 162, 4))                      # histogram of SHA-256 results, bins of 4 bits
    h = [0] * (len(edges) - 1)
    for v in changed['sha256']:
        if edges[0] <= v < edges[-1]:
            h[(v - edges[0]) // 4] += 1
    res['hist'] = dict(edges=edges, counts=h, outside=trials - sum(h))
    a, b = 'Transfer $100 to KC', 'Transfer $900 to KC'
    da, db = hashlib.sha256(a.encode()).hexdigest(), hashlib.sha256(b.encode()).hexdigest()
    res['demo'] = dict(a=a, b=b, da=da, db=db, bits=(int(da, 16) ^ int(db, 16)).bit_count())
    return res


# ------------------------------------------------------------------ 2. birthday bound
def birthday(trials=300, sizes=(16, 20, 24, 28)):
    rows = []
    for bits in sizes:
        counts = []
        for t in range(trials):
            seen, i = set(), 0
            prefix = f'{SEED}-{bits}-{t}-'.encode()
            while True:
                h = int.from_bytes(hashlib.sha256(prefix + str(i).encode()).digest()[:4], 'big') >> (32 - bits)
                i += 1
                if h in seen:
                    break
                seen.add(h)
            counts.append(i)
        s = summary(counts)
        s.update(bits=bits, space=2**bits, theory=math.sqrt(math.pi / 2 * 2**bits), median=st.median(counts))
        s['ratio'] = s['mean'] / s['theory']
        s['se'] = s['sd'] / math.sqrt(trials)
        rows.append(s)
    return rows


# ------------------------------------------------------------------ 3. password storage
def timings():
    pw, salt = b'correct horse battery', b'0123456789abcdef'

    def timed(fn, inner, reps):
        out = []
        for _ in range(reps):
            t = time.perf_counter()
            for _ in range(inner):
                fn()
            out.append((time.perf_counter() - t) / inner)
        return dict(median=st.median(out), min=min(out), max=max(out), reps=reps)

    return dict(
        date=date.today().isoformat(), python=platform.python_version(), system=platform.system(),
        sha256=timed(lambda: hashlib.sha256(salt + pw).digest(), 200000, 15),
        pbkdf2=timed(lambda: hashlib.pbkdf2_hmac('sha256', pw, salt, 600000), 1, 15),
        scrypt=timed(lambda: hashlib.scrypt(pw, salt=salt, n=2**17, r=8, p=1, maxmem=2**28), 1, 15))


def storage(t):
    """Average time to find a RANDOM password = half of the search space / guesses per second."""
    spaces = [('8 lowercase letters', 26**8), ('8 mixed characters', 94**8),
              ('5 random words', 7776**5), ('15 lowercase letters', 26**15)]
    year = 365.25 * 86400
    rows = []
    for name, n in spaces:
        r = dict(name=name, space=n, bits=math.log2(n))
        for k in ('sha256', 'pbkdf2', 'scrypt'):
            r[k + '_years'] = n / 2 * t[k]['median'] / year
        rows.append(r)
    return dict(timing=t, rows=rows, slow_pbkdf2=t['pbkdf2']['median'] / t['sha256']['median'],
                slow_scrypt=t['scrypt']['median'] / t['sha256']['median'])


if __name__ == '__main__':
    old = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else None
    t = timings() if old is None or '--retime' in sys.argv else old['storage']['timing']
    d = dict(seed=SEED, avalanche=avalanche(), birthday=birthday(), storage=storage(t),
             case=dict(days_notice_to_scan=(date(2017, 3, 10) - date(2017, 3, 8)).days,
                       days_notice_to_theft=(date(2017, 5, 13) - date(2017, 3, 8)).days,
                       days_found_to_public=(date(2017, 9, 7) - date(2017, 7, 29)).days))
    json.dump(d, open(OUT, 'w', encoding='utf-8'), indent=1)
    print(json.dumps(d, indent=1))
