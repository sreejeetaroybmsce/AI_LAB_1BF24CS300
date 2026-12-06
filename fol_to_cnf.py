"""
Lab 10: Convert a First Order Logic statement into CNF.

Input syntax (type it exactly like this):
    forall x (Student(x) -> exists y Likes(x, y))
  ~   NOT        &  AND        |  OR        ->  implies        <->  iff
  forall / exists   quantifiers
  variables are lowercase (x, y), constants and functions start with a capital (John, F(x))
"""
import re
from itertools import count

# ---------------------------------------------------------------- parser
def tokenize(s):
    return re.findall(r"<->|->|[A-Za-z_]\w*|[()~&|,]", s)

class Parser:
    def __init__(self, text):
        self.t, self.i = tokenize(text), 0
    def peek(self): return self.t[self.i] if self.i < len(self.t) else None
    def next(self):
        tok = self.peek(); self.i += 1; return tok
    def eat(self, tok):
        if self.next() != tok: raise SyntaxError(f"expected '{tok}'")

    def parse(self):
        f = self.iff()
        if self.peek() is not None: raise SyntaxError("extra input: " + self.peek())
        return f
    def iff(self):
        f = self.imp()
        while self.peek() == "<->":
            self.next(); f = ("iff", f, self.imp())
        return f
    def imp(self):                       # right associative
        f = self.orr()
        if self.peek() == "->":
            self.next(); return ("imp", f, self.imp())
        return f
    def orr(self):
        f = self.andd()
        while self.peek() == "|":
            self.next(); f = ("or", f, self.andd())
        return f
    def andd(self):
        f = self.unary()
        while self.peek() == "&":
            self.next(); f = ("and", f, self.unary())
        return f
    def unary(self):
        tok = self.peek()
        if tok == "~":
            self.next(); return ("not", self.unary())
        if tok in ("forall", "exists"):
            self.next(); v = self.next()
            return (tok, v, self.unary())
        if tok == "(":
            self.next(); f = self.iff(); self.eat(")"); return f
        return self.atom()
    def atom(self):
        name = self.next(); args = []
        if self.peek() == "(":
            self.next()
            args.append(self.term())
            while self.peek() == ",":
                self.next(); args.append(self.term())
            self.eat(")")
        return ("pred", name, tuple(args))
    def term(self):
        name = self.next()
        if self.peek() == "(":
            self.next(); args = [self.term()]
            while self.peek() == ",":
                self.next(); args.append(self.term())
            self.eat(")")
            return ("func", name, tuple(args))
        return ("var", name) if name[0].islower() else ("const", name)

# ---------------------------------------------------------------- printing
def show_term(t):
    if t[0] in ("var", "const"): return t[1]
    return f"{t[1]}({', '.join(show_term(a) for a in t[2])})"

def show(f, top=True):
    k = f[0]
    if k == "pred":
        return f[1] + (f"({', '.join(show_term(a) for a in f[2])})" if f[2] else "")
    if k == "not": return "¬" + show(f[1], False)
    if k in ("forall", "exists"):
        return ("∀" if k == "forall" else "∃") + f[1] + " " + show(f[2], False)
    sym = {"and": " ∧ ", "or": " ∨ ", "imp": " → ", "iff": " ↔ "}[k]
    s = show(f[1], False) + sym + show(f[2], False)
    return s if top else "(" + s + ")"

# ---------------------------------------------------------------- step 1
def eliminate_implication(f):
    k = f[0]
    if k == "pred": return f
    if k == "not": return ("not", eliminate_implication(f[1]))
    if k in ("forall", "exists"): return (k, f[1], eliminate_implication(f[2]))
    a, b = eliminate_implication(f[1]), eliminate_implication(f[2])
    if k == "imp": return ("or", ("not", a), b)                      # P -> Q  =  ~P | Q
    if k == "iff": return ("and", ("or", ("not", a), b), ("or", ("not", b), a))
    return (k, a, b)

# ---------------------------------------------------------------- step 2
def move_negation_in(f):
    k = f[0]
    if k == "pred": return f
    if k in ("and", "or"): return (k, move_negation_in(f[1]), move_negation_in(f[2]))
    if k in ("forall", "exists"): return (k, f[1], move_negation_in(f[2]))
    g = f[1]                                                         # k == "not"
    if g[0] == "pred": return f
    if g[0] == "not": return move_negation_in(g[1])                  # ~~P = P
    if g[0] == "and": return ("or",  move_negation_in(("not", g[1])), move_negation_in(("not", g[2])))
    if g[0] == "or":  return ("and", move_negation_in(("not", g[1])), move_negation_in(("not", g[2])))
    if g[0] == "forall": return ("exists", g[1], move_negation_in(("not", g[2])))
    if g[0] == "exists": return ("forall", g[1], move_negation_in(("not", g[2])))

# ---------------------------------------------------------------- step 3
def subst_term(t, m):
    if t[0] == "var": return m.get(t[1], t)
    if t[0] == "func": return ("func", t[1], tuple(subst_term(a, m) for a in t[2]))
    return t

def subst(f, m):
    k = f[0]
    if k == "pred": return ("pred", f[1], tuple(subst_term(a, m) for a in f[2]))
    if k == "not": return ("not", subst(f[1], m))
    if k in ("forall", "exists"):
        m2 = {a: b for a, b in m.items() if a != f[1]}
        return (k, f[1], subst(f[2], m2))
    return (k, subst(f[1], m), subst(f[2], m))

def standardize(f, counter=None, env=None):
    counter = counter or count(1); env = env or {}
    k = f[0]
    if k == "pred": return subst(f, env)
    if k == "not": return ("not", standardize(f[1], counter, env))
    if k in ("forall", "exists"):
        new = f"{f[1]}{next(counter)}"                               # x -> x1, x2, ...
        env2 = dict(env); env2[f[1]] = ("var", new)
        return (k, new, standardize(f[2], counter, env2))
    return (k, standardize(f[1], counter, env), standardize(f[2], counter, env))

# ---------------------------------------------------------------- step 4
def skolemize(f, universals=(), counter=None, env=None):
    counter = counter or count(1); env = env or {}
    k = f[0]
    if k == "pred": return subst(f, env)
    if k == "not": return ("not", skolemize(f[1], universals, counter, env))
    if k == "forall":
        return ("forall", f[1], skolemize(f[2], universals + (f[1],), counter, env))
    if k == "exists":
        name = f"SK{next(counter)}"
        # no universal outside -> Skolem constant, otherwise Skolem function
        sk = ("func", name, tuple(("var", u) for u in universals)) if universals else ("const", name)
        env2 = dict(env); env2[f[1]] = sk
        return skolemize(f[2], universals, counter, env2)
    return (k, skolemize(f[1], universals, counter, env), skolemize(f[2], universals, counter, env))

# ---------------------------------------------------------------- step 5
def drop_universal(f):
    if f[0] == "forall": return drop_universal(f[2])
    if f[0] in ("and", "or"): return (f[0], drop_universal(f[1]), drop_universal(f[2]))
    if f[0] == "not": return ("not", drop_universal(f[1]))
    return f

# ---------------------------------------------------------------- step 6
def distribute(f):
    if f[0] == "and": return ("and", distribute(f[1]), distribute(f[2]))
    if f[0] == "or":
        a, b = distribute(f[1]), distribute(f[2])
        if a[0] == "and":                                           # (A & B) | C = (A|C) & (B|C)
            return ("and", distribute(("or", a[1], b)), distribute(("or", a[2], b)))
        if b[0] == "and":                                           # A | (B & C) = (A|B) & (A|C)
            return ("and", distribute(("or", a, b[1])), distribute(("or", a, b[2])))
        return ("or", a, b)
    return f

# ---------------------------------------------------------------- step 7
def split_clauses(f):
    if f[0] == "and": return split_clauses(f[1]) + split_clauses(f[2])
    return [f]

def literals(f):
    return literals(f[1]) + literals(f[2]) if f[0] == "or" else [f]

def to_cnf(text):
    f = Parser(text).parse()
    print(f"Statement                 : {show(f)}\n")
    steps = [("Step 1  Eliminate →       ", eliminate_implication),
             ("Step 2  Move ¬ inward     ", move_negation_in),
             ("Step 3  Standardize vars  ", standardize),
             ("Step 4  Skolemize         ", skolemize),
             ("Step 5  Drop ∀            ", drop_universal),
             ("Step 6  Distribute ∨ over ∧", distribute)]
    for name, fn in steps:
        f = fn(f)
        print(f"{name}: {show(f)}")
    clauses = split_clauses(f)
    print("Step 7  Split into clauses:")
    for i, c in enumerate(clauses, 1):
        print(f"   Clause {i}: {' ∨ '.join(show(l) for l in literals(c))}")
    return clauses

if __name__ == "__main__":
    print("Syntax: ~ NOT, & AND, | OR, -> implies, forall x, exists y")
    print("Variables lowercase, constants/functions Capitalised\n")
    stmt = input("Enter FOL statement (blank = demo): ").strip()
    if not stmt:
        stmt = "forall x ((forall y (Animal(y) -> Loves(x, y))) -> (exists y Loves(y, x)))"
    print()
    to_cnf(stmt)
