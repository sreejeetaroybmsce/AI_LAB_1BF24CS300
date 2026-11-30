# Resolution refutation in first order logic
def is_var(t):
    return isinstance(t, str) and t[0].islower()

def walk(t, theta):
    while is_var(t) and t in theta:
        t = theta[t]
    return t

def occurs(v, t, theta):
    t = walk(t, theta)
    if t == v:
        return True
    if isinstance(t, tuple):
        return any(occurs(v, a, theta) for a in t[1:])
    return False

def unify(x, y, theta=None):
    """Return a substitution (dict) that unifies x and y, or None."""
    if theta is None:
        theta = {}
    x, y = walk(x, theta), walk(y, theta)
    if x == y:
        return theta
    if is_var(x):
        return bind(x, y, theta)
    if is_var(y):
        return bind(y, x, theta)
    if isinstance(x, tuple) and isinstance(y, tuple):
        if x[0] != y[0] or len(x) != len(y):
            return None
        for a, b in zip(x[1:], y[1:]):
            theta = unify(a, b, theta)
            if theta is None:
                return None
        return theta
    return None

def bind(v, t, theta):
    if occurs(v, t, theta):          # occurs check
        return None
    new = dict(theta)
    new[v] = t
    return new

def resolve(t, theta):
    t = walk(t, theta)
    if isinstance(t, tuple):
        return (t[0],) + tuple(resolve(a, theta) for a in t[1:])
    return t

def fmt(t):
    if isinstance(t, tuple):
        return t[0] + "(" + ", ".join(fmt(a) for a in t[1:]) + ")"
    return t

from itertools import count

# A literal is (negated?, predicate-term).  A clause is a frozenset of literals.
def neg(l): return (not l[0], l[1])

def lit_str(l): return ("~" if l[0] else "") + fmt(l[1])
def clause_str(c): return " v ".join(sorted(lit_str(l) for l in c)) or "[]"

def rename(c, k):
    def r(t):
        if isinstance(t, tuple): return (t[0],) + tuple(r(a) for a in t[1:])
        return f"{t}{k}" if is_var(t) else t
    return frozenset((n, r(t)) for n, t in c)

def subst(c, th):
    return frozenset((n, resolve(t, th)) for n, t in c)

def resolvents(c1, c2):
    out = []
    for l1 in c1:
        for l2 in c2:
            if l1[0] != l2[0]:
                th = unify(l1[1], l2[1])
                if th is not None:
                    new = subst((c1 - {l1}) | (c2 - {l2}), th)
                    out.append((new, th))
    return out

def prove(kb, negated_query):
    clauses = [frozenset(c) for c in kb] + [frozenset(negated_query)]
    origin = {}
    for i, c in enumerate(clauses): origin[c] = ("given", i + 1)
    ids = {c: i + 1 for i, c in enumerate(clauses)}
    counter = count(len(clauses) + 1)
    k = count(1)
    seen = set(clauses)
    changed = True
    while changed:
        changed = False
        cur = list(clauses)
        for i in range(len(cur)):
            for j in range(i + 1, len(cur)):
                a, b = cur[i], rename(cur[j], next(k))
                for new, th in resolvents(a, b):
                    if any(l in new and neg(l) in new for l in new):
                        continue          # tautology
                    if new in seen:
                        continue
                    seen.add(new)
                    n = next(counter)
                    ids[new] = n
                    origin[new] = ("res", ids[cur[i]], ids[cur[j]], th)
                    clauses.append(new)
                    changed = True
                    if not new:
                        return clauses, ids, origin
    return clauses, ids, origin

def print_proof(clauses, ids, origin):
    empty = frozenset()
    if empty not in ids:
        print("Empty clause NOT derived: query cannot be proved.")
        return False
    byid = {v: c for c, v in ids.items()}
    needed, stack = set(), [ids[empty]]
    while stack:
        n = stack.pop()
        if n in needed: continue
        needed.add(n)
        o = origin[byid[n]]
        if o[0] == "res": stack += [o[1], o[2]]
    for n in sorted(needed):
        c = byid[n]; o = origin[c]
        if o[0] == "given":
            print(f"{n:3d}. {clause_str(c):45s} [given]")
        else:
            print(f"{n:3d}. {clause_str(c):45s} [resolve {o[1]}, {o[2]}]")
    print("\nEmpty clause derived => KB ^ ~Query is unsatisfiable => QUERY PROVED")
    return True

if __name__ == "__main__":
    print("""Knowledge base (English):
 a. John likes all kinds of food.
 b. Apples and vegetables are food.
 c. Anything anyone eats and is not killed by is food.
 d. Anil eats peanuts and is still alive.
 e. Harry eats everything that Anil eats.
 f. Anyone who is alive is not killed.
Query: John likes peanuts.
""")
    L = lambda p, *a: (False, (p,) + a)
    N = lambda p, *a: (True, (p,) + a)
    kb = [
        [N("Food", "x"), L("Likes", "John", "x")],
        [L("Food", "Apple")],
        [L("Food", "Vegetables")],
        [N("Eats", "x", "y"), L("Killed", "x"), L("Food", "y")],
        [L("Eats", "Anil", "Peanuts")],
        [L("Alive", "Anil")],
        [N("Eats", "Anil", "x"), L("Eats", "Harry", "x")],
        [N("Alive", "x"), N("Killed", "x")],
    ]
    neg_query = [N("Likes", "John", "Peanuts")]
    print("Clauses in CNF:")
    for i, c in enumerate(kb + [neg_query], 1):
        print(f"{i:3d}. {clause_str(frozenset(c))}")
    print("   (clause 9 is the negated query)\n")
    print("Resolution proof:")
    res = prove(kb, neg_query)
    print_proof(*res)
