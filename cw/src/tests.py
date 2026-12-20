import pytest
from modules.avl import AVLTree
from main import run_command


def check_balance(node):
    if node is None:
        return 0

    left = check_balance(node.left)
    right = check_balance(node.right)

    assert abs(left - right) <= 1
    assert node.height == 1 + max(left, right)

    return node.height


def test_empty_tree():
    tree = AVLTree()

    assert tree.get("Apple") is None
    assert tree.delete("Apple") is False
    assert tree.lower("Apple") is None
    assert list(tree.range("Apple", "Samsung")) == []


def test_put_get_and_update():
    tree = AVLTree()

    tree.put("Apple", 100)
    assert tree.get("Apple") == 100

    tree.put("Apple", 200)
    assert tree.get("Apple") == 200


def test_delete():
    tree = AVLTree()

    tree.put("Apple", 100)
    tree.put("Samsung", 200)
    tree.put("Xiaomi", 300)

    assert tree.delete("Samsung") is True
    assert tree.get("Samsung") is None
    assert tree.get("Apple") == 100
    assert tree.get("Xiaomi") == 300

    assert tree.delete("Sony") is False


def test_range():
    tree = AVLTree()

    tree.put("Apple", 100)
    tree.put("Samsung", 200)
    tree.put("Xiaomi", 300)

    assert list(tree.range("Apple", "Samsung")) == [("Apple", 100), ("Samsung", 200)]

    assert list(tree.range("Samsung", "Samsung")) == [("Samsung", 200)]

    assert tree.count_range("Apple", "Xiaomi") == 3


def test_lower():
    tree = AVLTree()

    tree.put("Apple", 100)
    tree.put("Samsung", 200)
    tree.put("Xiaomi", 300)

    assert tree.lower("Apple") == ("Apple", 100)
    assert tree.lower("Sam") == ("Samsung", 200)
    assert tree.lower("Acer") == ("Apple", 100)
    assert tree.lower("Zara") is None


def test_avl_balance():
    tree = AVLTree()

    for i in range(65):
        tree.put(f"Product{i}", i)

    check_balance(tree.root)


def test_delete_keeps_balance():
    tree = AVLTree()

    for name, price in [
        ("Dell", 40),
        ("Apple", 20),
        ("Samsung", 60),
        ("Acer", 10),
        ("HP", 30),
        ("Sony", 50),
        ("Xiaomi", 70)
    ]:
        tree.put(name, price)

    tree.delete("Dell")
    check_balance(tree.root)


def test_main():
    tree = AVLTree()

    assert run_command("PUT Apple 100", tree) == "OK"
    assert run_command("PUT Samsung 200", tree) == "OK"
    assert run_command("GET Apple", tree) == "VALUE 100"
    assert run_command("GET Xiaomi", tree) == "NONE"
    assert run_command("LOWER Sam", tree) == "VALUE Samsung 200"
    assert run_command("RANGE Apple Samsung", tree) == "ITEMS 2\nApple 100\nSamsung 200"
    assert run_command("DEL Apple", tree) == "OK"
    assert run_command("DEL Apple", tree) == "Error: NOT_FOUND"

def test_command_errors():
    tree = AVLTree()

    assert run_command("PUT Apple -100", tree) == "Error: INPUT"
    assert run_command("PUT Apple 1000000001", tree) == "Error: INPUT"
    assert run_command("PUT Apple abc", tree) == "Error: INPUT"
    assert run_command("GET", tree) == "Error: INPUT"
    assert run_command("UNKNOWN Apple", tree) == "Error: COMMAND"
    assert run_command("RANGE Xiaomi Apple", tree) == "Error: RANGE"
    assert run_command("DEL Xiaomi", tree) == "Error: NOT_FOUND"