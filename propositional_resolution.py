# Propositional logic: prove a query from a knowledge base using RESOLUTION
# (proof by refutation: add NOT query to the KB and try to derive the empty clause)
#
# A sentence is a symbol (string) or a tuple:
#   ("not", s)   ("and", a, b)   ("or", a, b)   ("imp", a, b)   ("iff", a, b)

# ---------------------------------------------------------------- convert to CNF
def eliminate(s):
    """Step 1: remove -> and <->"""
    if isinstance(s, str):
        return s
    op = s[0]
    if op == "not":
        return ("not", eliminate(s[1]))
    a, b = eliminate(s[1]), eliminate(s[2])
    if op == "imp":                                  # P -> Q  =  ~P v Q
        return ("or", ("not", a), b)
    if op == "iff":                                  # P <-> Q = (~P v Q) ^ (~Q v P)
        return ("and", ("or", ("not", a), b), ("or", ("not", b), a))
    return (op, a, b)


def move_not_in(s):
    """Step 2: push ~ inward (De Morgan, double negation)"""
    if isinstance(s, str):
        return s
    if s[0] in ("and", "or"):
        return (s[0], move_not_in(s[1]), move_not_in(s[2]))
    g = s[1]                                         # s = ("not", g)
    if isinstance(g, str):
        return s
    if g[0] == "not":
        return move_not_in(g[1])
    if g[0] == "and":
        return ("or", move_not_in(("not", g[1])), move_not_in(("not", g[2])))
    return ("and", move_not_in(("not", g[1])), move_not_in(("not", g[2])))   # g[0] == "or"


def distribute(s):
    """Step 3: distribute v over ^  ->  set of clauses (each clause is a frozenset of literals)"""
    if isinstance(s, str):
        return [frozenset([s])]
    if s[0] == "not":
        return [frozenset(["~" + s[1]])]
    if s[0] == "and":
        return distribute(s[1]) + distribute(s[2])
    return [a | b for a in distribute(s[1]) for b in distribute(s[2])]       # "or"


def to_clauses(s):
    out = []
    for c in distribute(move_not_in(eliminate(s))):
        if not any(neg(l) in c for l in c) and c not in out:    # drop tautologies like P v ~P
            out.append(c)
    return out


# ---------------------------------------------------------------- resolution
def neg(lit):
    return lit[1:] if lit.startswith("~") else "~" + lit


def show_clause(c):
    return " v ".join(sorted(c)) if c else "[ ] (empty)"


def resolve_pair(c1, c2):
    """All resolvents of two clauses (one complementary pair at a time)."""
    out = []
    for l in c1:
        if neg(l) in c2:
            out.append((c1 - {l}) | (c2 - {neg(l)}))
    return out


def resolution(kb, query):
    clauses, parents = [], {}
    for s in kb:
        for c in to_clauses(s):
            if c not in clauses:
                clauses.append(c)
    n_kb = len(clauses)
    for c in to_clauses(("not", query)):                 # negate the query
        if c not in clauses:
            clauses.append(c)

    print("Clauses (CNF):")
    for i, c in enumerate(clauses, 1):
        tag = "  <- negated query" if i > n_kb else ""
        print(f"  {i:2d}. {show_clause(c)}{tag}")
    print()

    while True:
        new_found = False
        cur = list(clauses)
        for i in range(len(cur)):
            for j in range(i + 1, len(cur)):
                for r in resolve_pair(cur[i], cur[j]):
                    if any(neg(l) in r for l in r) or r in clauses:
                        continue
                    clauses.append(r)
                    parents[len(clauses)] = (clauses.index(cur[i]) + 1, clauses.index(cur[j]) + 1)
                    new_found = True
                    if not r:                            # empty clause -> contradiction
                        print_proof(clauses, parents)
                        return True
        if not new_found:                                # nothing new -> cannot prove
            return False


def print_proof(clauses, parents):
    empty_id = len(clauses)
    needed, stack = set(), [empty_id]
    while stack:
        k = stack.pop()
        if k in needed:
            continue
        needed.add(k)
        if k in parents:
            stack.extend(parents[k])
    print("Proof:")
    for k in sorted(needed):
        if k in parents:
            print(f"  {k:2d}. {show_clause(clauses[k-1]):28s} [resolve {parents[k][0]} and {parents[k][1]}]")
        else:
            print(f"  {k:2d}. {show_clause(clauses[k-1]):28s} [given]")


def text(s):
    if isinstance(s, str):
        return s
    sym = {"and": "^", "or": "v", "imp": "->", "iff": "<->"}
    if s[0] == "not":
        return "~" + text(s[1])
    return f"({text(s[1])} {sym[s[0]]} {text(s[2])})"


if __name__ == "__main__":
    # Knowledge base:  Rain -> Wet,  Wet -> Slippery,  Rain
    kb = [("imp", "Rain", "Wet"),
          ("imp", "Wet", "Slippery"),
          "Rain"]

    print("Knowledge base:", ",  ".join(text(s) for s in kb))

    for query in ("Slippery", ("and", "Slippery", ("not", "Wet"))):
        print("\n" + "=" * 60)
        print("Query:", text(query), "\n")
        if resolution(kb, query):
            print("\nEmpty clause derived => KB ^ ~Query is unsatisfiable => QUERY PROVED")
        else:
            print("No new clauses can be generated => QUERY CANNOT BE PROVED")
