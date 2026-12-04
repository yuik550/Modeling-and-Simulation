import random

def ask_int(msg, minimum=1):
    while True:
        try:
            v = int(input(msg))
            if v >= minimum:
                return v
        except ValueError:
            pass
        print(f"Please enter a whole number >= {minimum}.")

def ask_float(msg, minimum=0.0):
    while True:
        try:
            v = float(input(msg))
            if v >= minimum:
                return v
        except ValueError:
            pass
        print(f"Please enter a number >= {minimum:g}.")

def ask_yes_no(msg):
    while True:
        a = input(msg + " (yes/no): ").strip().lower()
        if a in ("yes", "no"):
            return a == "yes"
        print("Please answer yes or no.")

def ask_quantity(msg):
    while True:
        q = ask_int(msg)
        if q % 10 == 0:
            return q
        print("The quantity must be in bundles of 10 (10, 20, 30, ...).")

def ask_probs(labels, question):
    n = len(labels)
    if ask_yes_no(question):
        return [1 / n] * n
    while True:
        probs = [ask_float(f"  Probability of {x}: ") for x in labels]
        total = round(sum(probs), 6)
        if total == 1:
            return probs
        if total > 1:
            print("The sum of the probabilities is more than one, try to enter other probabilities.")
        else:
            print("The sum of the probabilities is less than one, try to enter other probabilities.")

def make_rows(labels, probs):
    rows, cum, low = [], 0.0, 1
    for v, p in zip(labels, probs):
        cum += p
        high = round(cum * 100)
        rows.append({"value": v, "prob": p, "cum": min(cum, 1.0), "low": low, "high": high})
        low = high + 1
    rows[-1]["high"] = 100
    return rows

def digits(n):
    return "00" if n == 100 else f"{n:02d}"

def span(r):
    return f"{digits(r['low'])} - {digits(r['high'])}" if r["low"] <= r["high"] else "(none)"

def lookup(rows, d):
    for r in rows:
        if r["low"] <= d <= r["high"]:
            return r["value"]

def get_digit(auto, prompt):
    if auto:
        return random.randint(1, 100)
    while True:
        try:
            d = int(input(prompt))
            if 0 <= d <= 100:
                return 100 if d == 0 else d
        except ValueError:
            pass
        print("Please enter a random digit from 00 to 99.")

def print_grid(title, cols, lines, rule_before=None):
    w = [max(len(c), *(len(l[i]) for l in lines)) for i, c in enumerate(cols)]
    sep = "+" + "+".join("-" * (x + 2) for x in w) + "+"
    fmt = lambda cells: "| " + " | ".join(c.rjust(w[i]) for i, c in enumerate(cells)) + " |"
    print(f"\n{title}")
    print(sep); print(fmt(cols)); print(sep)
    for i, l in enumerate(lines):
        if i == rule_before:
            print(sep)
        print(fmt(l))
    print(sep)

def print_type_table(types):
    lines = [[r["value"], f"{r['prob']:.2f}", f"{r['cum']:.2f}", span(r)] for r in types]
    print_grid("Table 1: Newsday Type Probability Distribution",
               ["Newsday Type", "Probability", "Cumulative", "Random-Digit Range"], lines)

def print_demand_table(demand_values, tables, type_names):
    cols = ["Demand"]
    for t in type_names:
        cols += [f"{t} Prob", f"{t} Cum", f"{t} Digits"]
    lines = []
    for i, dv in enumerate(demand_values):
        line = [str(dv)]
        for t in type_names:
            r = tables[t][i]
            line += [f"{r['prob']:.2f}", f"{r['cum']:.2f}", span(r)]
        lines.append(line)
    print_grid("Table 2: Newspaper Demand Probability Distribution (Good, Fair, Poor)", cols, lines)

def simulate(days, qty, buy_price, sell_price, salvage_price, lost_price, types, tables, auto):
    log = []
    for day in range(1, days + 1):
        rt = get_digit(auto, f"Day {day} - random digit for newsday type: ")
        nd = lookup(types, rt)
        rd = get_digit(auto, f"Day {day} - random digit for demand: ")
        dem = lookup(tables[nd], rd)
        sold = min(dem, qty)
        revenue = sold * sell_price
        cost = qty * buy_price
        lost = max(0, dem - qty) * lost_price
        salvage = max(0, qty - dem) * salvage_price
        profit = revenue - cost - lost + salvage
        log.append({"day": day, "rt": rt, "type": nd, "rd": rd, "dem": dem,
                    "revenue": revenue, "cost": cost, "lost": lost,
                    "salvage": salvage, "profit": profit})
    return log

def print_simulation(log):
    cols = ["Day", "Random Digit (Type)", "Newsday Type", "Random Digit (Demand)", "Demand",
            "Revenue", "Cost", "Lost Profit", "Salvage", "Daily Profit"]
    lines = [[str(r["day"]), digits(r["rt"]), r["type"], digits(r["rd"]), str(r["dem"]),
              f"{r['revenue']:.2f}", f"{r['cost']:.2f}", f"{r['lost']:.2f}",
              f"{r['salvage']:.2f}", f"{r['profit']:.2f}"] for r in log]
    total = lambda k: sum(r[k] for r in log)
    lines.append(["Total", "", "", "", "", f"{total('revenue'):.2f}", f"{total('cost'):.2f}",
                  f"{total('lost'):.2f}", f"{total('salvage'):.2f}", f"{total('profit'):.2f}"])
    print_grid("Table 3: Daily Simulation Table", cols, lines, rule_before=len(lines) - 1)
    print(f"\nAverage daily profit: {total('profit') / len(log):.2f}")

def main():
    print("--- Simulation settings ---")
    days = ask_int("Number of simulation days: ")
    qty = ask_quantity("Daily newspaper purchase quantity (bundles of 10): ")
    buy_price = ask_float("Purchase price per newspaper: ")
    sell_price = ask_float("Selling price per newspaper: ")
    salvage_price = ask_float("Salvage value per newspaper: ")
    lost_price = ask_float("Lost profit per newspaper: ")

    print("\n--- Newsday Type ---")
    type_names = ["Good", "Fair", "Poor"]
    types = make_rows(type_names, ask_probs(type_names, "Do all newsday types have the same probability?"))

    print("\n--- Newspaper Demand ---")
    n = ask_int("How many different demand values? ")
    demand_values = [ask_float(f"  Demand value #{i + 1}: ") for i in range(n)]
    demand_values = [int(v) if v == int(v) else v for v in demand_values]
    tables = {}
    for t in type_names:
        print(f"\n{t} days:")
        tables[t] = make_rows(demand_values, ask_probs(demand_values, f"Do all demand values have the same probability on {t} days?"))

    auto = ask_yes_no("\nGenerate the random digits automatically?")
    print_type_table(types)
    print_demand_table(demand_values, tables, type_names)
    log = simulate(days, qty, buy_price, sell_price, salvage_price, lost_price, types, tables, auto)
    print_simulation(log)

if __name__ == "__main__":
    main()
