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

def ask_yes_no(msg):
    while True:
        a = input(msg + " (yes/no): ").strip().lower()
        if a in ("yes", "no"):
            return a == "yes"
        print("Please answer yes or no.")

def ask_float(msg):
    while True:
        try:
            return float(input(msg))
        except ValueError:
            print("Please enter a number.")

def build_distribution(label, unit):
    print(f"\n--- {label} ---")
    n = ask_int(f"How many different {unit} values? ")
    values = [ask_float(f"  {unit} value #{i + 1}: ") for i in range(n)]
    values = [int(v) if v == int(v) else v for v in values]

    if ask_yes_no(f"Do all {unit} values have the same probability?"):
        probs = [1 / n] * n
    else:
        while True:
            probs = [ask_float(f"  Probability of {values[i]}: ") for i in range(n)]
            total = round(sum(probs), 6)
            if total == 1:
                break
            if total > 1:
                print("The sum of the probabilities is more than one, try to enter other probabilities.")
            else:
                print("The sum of the probabilities is less than one, try to enter other probabilities.")

    rows, cum, low = [], 0.0, 1
    for v, p in zip(values, probs):
        cum += p
        high = round(cum * 100)
        rows.append({"value": v, "prob": p, "cum": min(cum, 1.0), "low": low, "high": high})
        low = high + 1
    rows[-1]["high"] = 100
    return rows

def digits(n):
    return "00" if n == 100 else f"{n:02d}"

def print_table(title, header, rows):
    print(f"\n{title}")
    cols = [header, "Probability", "Cumulative", "Random-Digit Range"]
    lines = [[str(r["value"]), f"{r['prob']:.2f}", f"{r['cum']:.2f}",
              f"{digits(r['low'])} - {digits(r['high'])}" if r["low"] <= r["high"] else "(none)"]
             for r in rows]
    w = [max(len(c), *(len(l[i]) for l in lines)) for i, c in enumerate(cols)]
    sep = "+" + "+".join("-" * (x + 2) for x in w) + "+"
    fmt = lambda cells: "| " + " | ".join(c.rjust(w[i]) for i, c in enumerate(cells)) + " |"
    print(sep); print(fmt(cols)); print(sep)
    for l in lines:
        print(fmt(l))
    print(sep)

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

def simulate(demand, lead, cycles, review, min_level, order_qty, start_inv, auto):
    inv, backlog = start_inv, 0
    pending = []
    log = []
    abs_day = 0
    for c in range(1, cycles + 1):
        for d in range(1, review + 1):
            abs_day += 1
            for arr in [p for p in pending if p[0] == abs_day]:
                inv += arr[1]
                pending.remove(arr)
            beg = inv
            fill = min(backlog, inv)
            backlog -= fill
            inv -= fill
            rd = get_digit(auto, f"Cycle {c} day {d} - random digit for demand: ")
            dem = lookup(demand, rd)
            if dem <= inv:
                inv -= dem
            else:
                backlog += dem - inv
                inv = 0
            row = {"cycle": c, "day": d, "beg": beg, "rd": rd, "dem": dem,
                   "end": inv, "short": backlog, "oq": "-", "rl": "-", "until": "-"}
            if d == review and inv - backlog < min_level:
                rl = get_digit(auto, f"Cycle {c} - random digit for lead time: ")
                lt = lookup(lead, rl)
                pending.append((abs_day + lt + 1, order_qty))
                row["oq"], row["rl"] = order_qty, rl
            if pending:
                nxt = min(p[0] for p in pending)
                row["until"] = nxt - abs_day - 1 if nxt - abs_day - 1 >= 0 else "-"
            log.append(row)
    return log

def print_simulation(log):
    cols = ["Cycle", "Day", "Beginning Inv", "Random Digit", "Demand", "Ending Inv",
            "Shortage", "Order Qty", "Random Digit (LT)", "Days Until Arrival"]
    keys = ["cycle", "day", "beg", "rd", "dem", "end", "short", "oq", "rl", "until"]
    lines = []
    for r in log:
        cells = []
        for k in keys:
            v = r[k]
            cells.append(digits(v) if k in ("rd", "rl") and v != "-" else str(v))
        lines.append(cells)
    w = [max(len(c), *(len(l[i]) for l in lines)) for i, c in enumerate(cols)]
    sep = "+" + "+".join("-" * (x + 2) for x in w) + "+"
    fmt = lambda cells: "| " + " | ".join(c.rjust(w[i]) for i, c in enumerate(cells)) + " |"
    print("\nTable 3: Inventory Simulation Table")
    print(sep); print(fmt(cols)); print(sep)
    for i, l in enumerate(lines):
        print(fmt(l))
        if i + 1 < len(log) and log[i + 1]["cycle"] != log[i]["cycle"]:
            print(sep)
    print(sep)

def main():
    demand = build_distribution("Daily Demand", "demand")
    lead = build_distribution("Lead Time", "lead-time (days)")
    print("\n--- Simulation settings ---")
    cycles = ask_int("Simulation length (number of cycles): ")
    review = ask_int("Inventory review period (days between checks): ")
    min_level = ask_int("Minimum inventory level: ", 0)
    order_qty = ask_int("Order quantity: ")
    start_inv = ask_int("Starting inventory: ", 0)
    auto = ask_yes_no("Generate the random digits automatically?")
    print_table("Table 1: Daily Demand Probability Distribution", "Demand", demand)
    print_table("Table 2: Lead-Time Probability Distribution", "Lead Time", lead)
    log = simulate(demand, lead, cycles, review, min_level, order_qty, start_inv, auto)
    print_simulation(log)

if __name__ == "__main__":
    main()
