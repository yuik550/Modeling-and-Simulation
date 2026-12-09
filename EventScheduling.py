def fmt(x):
    return str(int(x)) if float(x).is_integer() else str(round(x, 4))


def ask_number(msg, minimum=None, integer=False):
    while True:
        s = input(msg).strip()
        try:
            v = float(s)
        except ValueError:
            print("Please enter a number.")
            continue
        if integer and not v.is_integer():
            print("Please enter a whole number.")
            continue
        if minimum is not None and v < minimum:
            print(f"The value must be at least {fmt(minimum)}.")
            continue
        return int(v) if v.is_integer() else v


def ask_yes_no(msg):
    while True:
        s = input(msg).strip().lower()
        if s in ("yes", "no"):
            return s == "yes"
        print("Please answer yes or no.")


def print_table(headers, rows):
    rows = [[str(c) for c in r] for r in rows]
    widths = [max(len(h), *(len(r[i]) for r in rows)) for i, h in enumerate(headers)]
    print("  ".join(h.rjust(w) for h, w in zip(headers, widths)))
    print("  ".join("-" * w for w in widths))
    for r in rows:
        print("  ".join(c.rjust(w) for c, w in zip(r, widths)))


def step1(iat, st):
    n = len(st)
    at, sst, dt, tis, rs = [], [], [], [], []
    for i in range(n):
        a = 0 if i == 0 else at[i - 1] + iat[i]
        s = max(dt[i - 1] if i else 0, a)
        d = s + st[i]
        at.append(a)
        sst.append(s)
        dt.append(d)
        tis.append(d - a)
        rs.append((rs[-1] if rs else 0) + (d - a))
    return at, sst, dt, tis, rs


def step2(at, dt, tis, rs, stop, threshold, inclusive):
    n = len(at)
    ORDER = {"A": 0, "D": 1, "E": 2}
    fel = []

    def add(kind, idx, time):
        fel.append((time, ORDER[kind], kind, idx))

    def fel_str():
        out = []
        for t, _, k, i in sorted(fel):
            out.append(f"(E,{fmt(t)})" if k == "E" else f"({k}{i + 1},{fmt(t)})")
        return ",".join(out) if out else "-"

    def line_str(line):
        return "-".join(f"(c{i + 1},{fmt(at[i])})" for i in line) if line else "-"

    add("A", 0, at[0])
    if stop is not None:
        add("E", -1, stop)

    LQ, LS = 0, 0
    line = []
    S = N = F = 0
    rows = []

    while fel:
        fel.sort()
        t = fel[0][0]

        if fel[0][2] == "E":
            if len(fel) > 1:
                rows.append([fmt(t), "E", LQ, LS, line_str(line), fel_str(), fmt(S), N, F])
            break

        batch = [e for e in fel if e[0] == t and e[2] != "E"]
        fel = [e for e in fel if e not in batch]
        labels = []

        for _, _, k, i in batch:
            labels.append(f"{k}{i + 1}")
            if k == "A":
                line.append(i)
                if LS == 0:
                    LS = 1
                    add("D", i, dt[i])
                else:
                    LQ += 1
                if i + 1 < n:
                    add("A", i + 1, at[i + 1])
            else:
                line.pop(0)
                N += 1
                S = rs[i]
                if tis[i] > threshold or (inclusive and tis[i] == threshold):
                    F += 1
                if LQ > 0:
                    LQ -= 1
                    add("D", line[0], dt[line[0]])
                else:
                    LS = 0

        rows.append([fmt(t), "/".join(labels), LQ, LS, line_str(line), fel_str(), fmt(S), N, F])

    return rows, S, N, F


def main():
    print("=== Event Scheduling / Time-Advance Simulation (single server) ===\n")
    n = ask_number("Number of customers: ", minimum=1, integer=True)

    iat = [0]
    print("Customer 1 arrives at time 0.")
    for i in range(2, n + 1):
        iat.append(ask_number(f"Interarrival time of customer {i}: ", minimum=0))
    st = [ask_number(f"Service time of customer {i}: ", minimum=0) for i in range(1, n + 1)]

    stop = None
    if ask_yes_no("Is there a stopping time? (yes/no): "):
        stop = ask_number("Stopping time: ", minimum=0)

    threshold = ask_number("Time in system to check for: ", minimum=0)
    inclusive = ask_yes_no(f"Does exactly {fmt(threshold)} count too ('{fmt(threshold)} or more')? "
                           f"(yes = or more, no = more than): ")

    at, sst, dt, tis, rs = step1(iat, st)
    print("\nSTEP 1: Compute Departure Time\n")
    rows = [[i + 1, "-" if i == 0 else fmt(iat[i]), fmt(at[i]), fmt(sst[i]), fmt(st[i]),
             fmt(dt[i]), fmt(tis[i]), fmt(rs[i])] for i in range(n)]
    print_table(["NO.", "IAT", "AT", "SST", "ST", "DT", "Time in System", "Running Sum"], rows)

    print("\nSTEP 2: Simulation Table\n")
    rows, S, N, F = step2(at, dt, tis, rs, stop, threshold, inclusive)
    print_table(["clock", "Event", "LQ(t)", "LS(t)", "Checkout line", "Future Event List", "S", "N", "F"], rows)

    phrase = f"{fmt(threshold)} or more" if inclusive else f"more than {fmt(threshold)}"
    print("\nRESULTS\n")
    print(f"Number of customers who spend {phrase} minutes in the system (F) = {F}")
    if N:
        print(f"Average response time = S / N = {fmt(S)} / {N} = {S / N:.2f}")
        print(f"Observed proportion   = F / N = {F} / {N} = {F / N:.2f}")
    else:
        print("No customer departed before the stopping time.")


if __name__ == "__main__":
    main()
