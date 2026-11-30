# Unification in first order logic
# Variables are lower-case strings, constants/functions start with upper case.
# A compound term is a tuple: (functor, arg1, arg2, ...)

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

def show(a, b):
    print(f"Unify  {fmt(a)}  and  {fmt(b)}")
    th = unify(a, b)
    if th is None:
        print("  -> FAILURE (not unifiable)\n")
    else:
        sub = {k: fmt(resolve(v, th)) for k, v in th.items()}
        print("  -> MGU =", sub if sub else "{}")
        print("  -> Unified expression:", fmt(resolve(a, th)), "\n")

if __name__ == "__main__":
    show(("Knows", "John", "x"), ("Knows", "John", "Jane"))
    show(("Knows", "John", "x"), ("Knows", "y", ("Mother", "y")))
    show(("Loves", "x", "Mary"), ("Loves", "Tom", "y"))
    show(("P", "x", ("F", "y")), ("P", ("G", "z"), ("F", "z")))
    show(("Knows", "John", "x"), ("Knows", "x", "Elizabeth"))
    show(("Eats", "Sam", "Rice"), ("Drinks", "Sam", "Rice"))
    show(("Q", "x"), ("Q", ("F", "x")))
