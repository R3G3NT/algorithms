from modules.avl import AVLTree


HEADER = "Course work for option 4.6, created by Riazanov Andrei."

HELP_TEXT = """Commands for option 4.6:
PUT name price - add or update a tariff
GET name - get tariff price
DEL name - delete a tariff
RANGE lo hi - print tariffs in range [lo, hi]
LOWER name - find the smallest name >= name"""


def parse_int(value):
    try:
        return int(value)
    except ValueError:
        return None

def read_line():
    try:
        return input()
    except EOFError:
        return None

def main():
    print(HEADER)

    mode_line = read_line()
    if mode_line is None:
        print("Error: INPUT")
        return

    mode_parts = mode_line.split()
    if len(mode_parts) != 1:
        print("Error: INPUT")
        return

    mode = parse_int(mode_parts[0])
    if mode is None:
        print("Error: INPUT")
        return

    if mode == 6:
        print(HELP_TEXT)
        return

    if mode != 1:
        print("Error: COMMAND")
        return

    q_line = read_line()
    if q_line is None:
        print("Error: INPUT")
        return

    q_parts = q_line.split()
    if len(q_parts) != 1:
        print("Error: INPUT")
        return

    q = parse_int(q_parts[0])
    if q is None or q < 0:
        print("Error: INPUT")
        return

    tree = AVLTree()

    for _ in range(q):
        cmd_line = read_line()

        if cmd_line is None:
            print("Error: INPUT")
            return

        parts = cmd_line.split()

        if not parts:
            print("Error: INPUT")
            continue

        command = parts[0]

        if command == "PUT":
            if len(parts) != 3:
                print("Error: INPUT")
                continue

            price = parse_int(parts[2])

            if price is None or price < 0 or price > 1_000_000_000:
                print("Error: INPUT")
                continue

            tree.put(parts[1], price)
            print("OK")

        elif command == "GET":
            if len(parts) != 2:
                print("Error: INPUT")
                continue

            price = tree.get(parts[1])

            if price is None:
                print("NONE")
            else:
                print(f"VALUE {price}")

        elif command == "DEL":
            if len(parts) != 2:
                print("Error: INPUT")
                continue

            if tree.delete(parts[1]):
                print("OK")
            else:
                print("Error: NOT_FOUND")

        elif command == "RANGE":
            if len(parts) != 3:
                print("Error: INPUT")
                continue

            lo = parts[1]
            hi = parts[2]

            if lo > hi:
                print("Error: RANGE")
                continue

            print(f"ITEMS {tree.count_range(lo, hi)}")

            for name, price in tree.range(lo, hi):
                print(f"{name} {price}")

        elif command == "LOWER":
            if len(parts) != 2:
                print("Error: INPUT")
                continue

            result = tree.lower(parts[1])

            if result is None:
                print("NONE")
            else:
                print(f"VALUE {result[0]} {result[1]}")

        else:
            print("Error: COMMAND")

if __name__ == "__main__":
    main()