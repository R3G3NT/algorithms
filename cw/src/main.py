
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


def run_command(command, tree):
    parts = command.split()

    if not parts:
        return "Error: INPUT"

    if parts[0] == "PUT":
        if len(parts) != 3:
            return "Error: INPUT"

        price = parse_int(parts[2])

        if price is None or price < 0 or price > 1_000_000_000:
            return "Error: INPUT"

        tree.put(parts[1], price)
        return "OK"

    elif parts[0] == "GET":
        if len(parts) != 2:
            return "Error: INPUT"

        price = tree.get(parts[1])

        if price is None:
            return "NONE"

        return f"VALUE {price}"

    elif parts[0] == "DEL":
        if len(parts) != 2:
            return "Error: INPUT"

        if tree.delete(parts[1]):
            return "OK"

        return "Error: NOT_FOUND"

    elif parts[0] == "RANGE":
        if len(parts) != 3:
            return "Error: INPUT"

        lo = parts[1]
        hi = parts[2]

        if lo > hi:
            return "Error: RANGE"

        result = [f"ITEMS {tree.count_range(lo, hi)}"]

        for name, price in tree.range(lo, hi):
            result.append(f"{name} {price}")

        return "\n".join(result)

    elif parts[0] == "LOWER":
        if len(parts) != 2:
            return "Error: INPUT"

        item = tree.lower(parts[1])

        if item is None:
            return "NONE"

        return f"VALUE {item[0]} {item[1]}"

    return "Error: COMMAND"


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

        print(run_command(cmd_line, tree))


if __name__ == "__main__":
    main()