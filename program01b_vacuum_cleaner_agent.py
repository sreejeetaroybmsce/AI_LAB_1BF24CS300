# Simple reflex vacuum cleaner agent in a two-room world (A and B)

def reflex_vacuum_agent(location, status):
    """Percept = (location, status). Returns an action."""
    if status == "Dirty":
        return "Suck"
    return "Right" if location == "A" else "Left"

def run(world, location, steps=6):
    print(f"Initial: A={world['A']}, B={world['B']}, agent in {location}")
    if world["A"] == "Clean" and world["B"] == "Clean":
        print(" Both rooms already clean, nothing to do\n")
        return
    for t in range(1, steps + 1):
        action = reflex_vacuum_agent(location, world[location])
        print(f" step {t}: percept=({location}, {world[location]:5s}) -> {action}")
        if action == "Suck":
            world[location] = "Clean"
        elif action == "Right":
            location = "B"
        else:
            location = "A"
        if world["A"] == "Clean" and world["B"] == "Clean":
            print(f" Both rooms clean after {t} actions "
                  f"(agent at {location})\n")
            return
    print()

if __name__ == "__main__":
    for a in ("Dirty", "Clean"):
        for b in ("Dirty", "Clean"):
            for loc in ("A", "B"):
                run({"A": a, "B": b}, loc)
