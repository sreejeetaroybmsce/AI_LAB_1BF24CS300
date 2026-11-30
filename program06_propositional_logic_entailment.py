# Propositional logic: does KB entail the query?  (truth-table enumeration)
from itertools import product

# A sentence is a symbol (string) or a tuple: ('not', s), ('and', a, b),
# ('or', a, b), ('imp', a, b), ('iff', a, b)
def holds(s, model):
    if isinstance(s, str):
        return model[s]
    op = s[0]
    if op == "not": return not holds(s[1], model)
    if op == "and": return holds(s[1], model) and holds(s[2], model)
    if op == "or":  return holds(s[1], model) or holds(s[2], model)
    if op == "imp": return (not holds(s[1], model)) or holds(s[2], model)
    if op == "iff": return holds(s[1], model) == holds(s[2], model)

def symbols(s, acc=None):
    acc = set() if acc is None else acc
    if isinstance(s, str):
        acc.add(s)
    else:
        for part in s[1:]:
            symbols(part, acc)
    return acc

def text(s):
    if isinstance(s, str): return s
    sym = {"and": "^", "or": "v", "imp": "->", "iff": "<->"}
    if s[0] == "not": return "~" + text(s[1])
    return f"({text(s[1])} {sym[s[0]]} {text(s[2])})"

def entails(kb, query):
    syms = sorted(symbols(kb) | symbols(query))
    print("KB    :", " ^ ".join(text(x) for x in kb))
    print("Query :", text(query), "\n")
    header = "  ".join(f"{s:>5}" for s in syms) + "   KB-true  Query"
    print(header)
    print("-" * len(header))
    ok = True
    for vals in product([True, False], repeat=len(syms)):
        model = dict(zip(syms, vals))
        kb_val = all(holds(x, model) for x in kb)
        q_val = holds(query, model)
        row = "  ".join(f"{str(v):>5}" for v in vals)
        print(f"{row}   {str(kb_val):>7}  {str(q_val):>5}")
        if kb_val and not q_val:
            ok = False
    return ok

if __name__ == "__main__":
    # Rain -> Wet,  Wet -> Slippery,  Rain
    kb = [("imp", "Rain", "Wet"), ("imp", "Wet", "Slippery"), "Rain"]
    q1 = "Slippery"
    print("=== Query 1 ===")
    print("\nKB entails query?", entails(kb, q1))

    print("\n=== Query 2 ===")
    q2 = ("and", "Slippery", ("not", "Wet"))
    print("\nKB entails query?", entails(kb, q2))
