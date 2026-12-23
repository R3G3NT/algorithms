from modules.avl import AVLTree


HEADER = "Course work for option 4.6, created by Riazanov Andrei."

HELP_TEXT = """Commands for option 4.6:
PUT name price - add or update a tariff
GET name - get tariff price
DEL name - delete a tariff
RANGE lo hi - print tariffs in range [lo, hi]
LOWER name - find the smallest name >= name
REKEY old_prefix new_prefix - rename tariffs by prefix"""


def parse_int(value):
    if not value:
        return None

    start = 1 if value[0] == "-" else 0
    if start == len(value):
        return None

    for char in value[start:]:
        if not ("0" <= char <= "9"):
            return None

    return int(value)


def read_line():
    try:
        return input()
    except EOFError:
        return None


def valid_name(name):
    if not 1 <= len(name) <= 64:
        return False

    for char in name:
        if not (
            "A" <= char <= "Z"
            or "a" <= char <= "z"
            or "0" <= char <= "9"
            or char == "_"
            or char == "-"
        ):
            return False

    return True


def run_command(command, tree, mode):
    parts = command.split()

    if not parts:
        return "Error: INPUT"

    if parts[0] == "PUT":
        if len(parts) != 3 or not valid_name(parts[1]):
            return "Error: INPUT"

        price = parse_int(parts[2])

        if price is None:
            return "Error: INPUT"

        if price < 0 or price > 1_000_000_000:
            return "Error: RANGE"

        tree.put(parts[1], price)
        return "OK"

    elif parts[0] == "GET":
        if len(parts) != 2 or not valid_name(parts[1]):
            return "Error: INPUT"

        price = tree.get(parts[1])

        if price is None:
            return "NONE"

        return f"VALUE {price}"

    elif parts[0] == "DEL":
        if len(parts) != 2 or not valid_name(parts[1]):
            return "Error: INPUT"

        if tree.delete(parts[1]):
            return "OK"

        return "Error: NOT_FOUND"

    elif parts[0] == "RANGE":
        if len(parts) != 3:
            return "Error: INPUT"

        lo = parts[1]
        hi = parts[2]

        if not valid_name(lo) or not valid_name(hi):
            return "Error: INPUT"

        if lo > hi:
            return "Error: RANGE"

        result = [f"ITEMS {tree.count_range(lo, hi)}"]

        for name, price in tree.range(lo, hi):
            result.append(f"{name} {price}")

        return "\n".join(result)

    elif parts[0] == "LOWER":
        if len(parts) != 2 or not valid_name(parts[1]):
            return "Error: INPUT"

        item = tree.lower(parts[1])

        if item is None:
            return "NONE"

        return f"VALUE {item[0]} {item[1]}"

    elif parts[0] == "REKEY":
        if mode == 1:
            return "Error: COMMAND"

        if len(parts) != 3:
            return "Error: INPUT"

        old_prefix = parts[1]
        new_prefix = parts[2]

        if not valid_name(old_prefix) or not valid_name(new_prefix):
            return "Error: INPUT"

        if mode == 8:
            count, error = tree.rekey8(old_prefix, new_prefix)
        else:
            count, error = tree.rekey9(old_prefix, new_prefix)

        if error is not None:
            return f"Error: {error}"

        return f"VALUE {count}"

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

    if mode not in (1, 8, 9):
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

    if q is None or q < 0 or q > 100_000:
        print("Error: INPUT")
        return

    tree = AVLTree()

    for _ in range(q):
        cmd_line = read_line()

        if cmd_line is None:
            print("Error: INPUT")
            return

        print(run_command(cmd_line, tree, mode))


if __name__ == "__main__":
    main()
