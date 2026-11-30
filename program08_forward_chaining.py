# Forward chaining over first order definite clauses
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

facts = [
    ("Parent", "Tom", "Bob"),
    ("Parent", "Tom", "Liz"),
    ("Parent", "Bob", "Ann"),
    ("Parent", "Bob", "Pat"),
    ("Male", "Tom"),
    ("Male", "Bob"),
    ("Female", "Liz"),
    ("Female", "Ann"),
    ("Female", "Pat"),
]

# (list of premises, conclusion)
rules = [
    ([("Parent", "x", "y"), ("Parent", "y", "z")], ("Grandparent", "x", "z")),
    ([("Grandparent", "x", "z"), ("Male", "x")], ("Grandfather", "x", "z")),
    ([("Grandparent", "x", "z"), ("Female", "z")], ("Granddaughter", "z", "x")),
]

def match_all(premises, known, theta):
    """Yield every substitution that satisfies all the premises."""
    if not premises:
        yield theta
        return
    first, rest = premises[0], premises[1:]
    for f in known:
        t2 = unify(first, f, theta)
        if t2 is not None:
            yield from match_all(rest, known, t2)

def forward_chain(facts, rules, query):
    known = list(facts)
    print("Initial facts:")
    for f in known: print("  ", fmt(f))
    rnd = 0
    while True:
        rnd += 1
        new = []
        for i, (prem, concl) in enumerate(rules, 1):
            for th in match_all(prem, known, {}):
                c = resolve(concl, th)
                if c not in known and c not in new:
                    new.append(c)
                    used = ", ".join(fmt(resolve(p, th)) for p in prem)
                    print(f"Round {rnd}: Rule {i}: {used}  =>  {fmt(c)}")
        if not new:
            print("No new facts can be inferred.")
            return False
        known += new
        if any(unify(query, k) is not None for k in known):
            print(f"\nQuery {fmt(query)} is derived. PROVED")
            return True

if __name__ == "__main__":
    print("Rules:")
    print("  1. Parent(x,y) ^ Parent(y,z) => Grandparent(x,z)")
    print("  2. Grandparent(x,z) ^ Male(x) => Grandfather(x,z)")
    print("  3. Grandparent(x,z) ^ Female(z) => Granddaughter(z,x)\n")
    q = ("Granddaughter", "Pat", "Tom")
    print("Query:", fmt(q), "\n")
    forward_chain(facts, rules, q)
    print("\n--- A query that cannot be proved ---")
    q2 = ("Grandfather", "Liz", "Ann")
    print("Query:", fmt(q2), "\n")
    r = forward_chain(facts, rules, q2)
    print("Query proved?", r)
