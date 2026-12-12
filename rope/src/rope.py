MAX_LEAF_LEN = 8


class RopeNode:
    def __init__(
        self,
        text: str = None,
        left=None,
        right=None
    ) -> None:
        self.text = text
        self.left = left
        self.right = right

        self.weight = 0
        self.size = 0
        self.height = 0

        self.update()

    def is_leaf(self) -> bool:
        return self.text is not None

    def update(self) -> None:
        if self.is_leaf():
            self.weight = len(self.text)
            self.size = len(self.text)
            self.height = 0
        else:
            left_size = self.left.size if self.left else 0
            right_size = self.right.size if self.right else 0

            left_h = self.left.height if self.left else -1
            right_h = self.right.height if self.right else -1

            self.weight = left_size
            self.size = left_size + right_size
            self.height = 1 + max(left_h, right_h)


class Rope:
    def __init__(self, data: str | RopeNode) -> None:
        if isinstance(data, str):
            self.root = self.build_from_string(data)
        else:
            self.root = data

    # Построение сбалансированного дерева
    def build_from_string(self, s: str) -> RopeNode:
        if not s:
            return None

        leaves = [
            RopeNode(text=s[i:i + MAX_LEAF_LEN])
            for i in range(0, len(s), MAX_LEAF_LEN)
        ]

        def build_balanced(start: int, end: int) -> RopeNode:
            if end - start == 1:
                return leaves[start]

            mid = (start + end) // 2

            left = build_balanced(start, mid)
            right = build_balanced(mid, end)

            return RopeNode(left=left, right=right)

        return build_balanced(0, len(leaves))

    # Работа с высотой и балансом
    def get_height(self, node: RopeNode | None) -> int:
        if node is None:
            return -1

        return node.height

    def get_balance(self, node: RopeNode | None) -> int:
        if node is None or node.is_leaf():
            return 0

        return (
            self.get_height(node.left)
            - self.get_height(node.right)
        )

    # Повороты без изменения исходных узлов
    def rotate_right(self, z: RopeNode) -> RopeNode:
        y = z.left

        new_right = RopeNode(
            left=y.right,
            right=z.right
        )

        return RopeNode(
            left=y.left,
            right=new_right
        )

    def rotate_left(self, z: RopeNode) -> RopeNode:
        y = z.right

        new_left = RopeNode(
            left=z.left,
            right=y.left
        )

        return RopeNode(
            left=new_left,
            right=y.right
        )

    # AVL-балансировка
    def rebalance(self, node: RopeNode) -> RopeNode:
        if node is None or node.is_leaf():
            return node

        balance = self.get_balance(node)

        # Перевес влево
        if balance > 1:
            if self.get_balance(node.left) < 0:
                new_left = self.rotate_left(node.left)

                node = RopeNode(
                    left=new_left,
                    right=node.right
                )

            return self.rotate_right(node)

        # Перевес вправо
        if balance < -1:
            if self.get_balance(node.right) > 0:
                new_right = self.rotate_right(node.right)

                node = RopeNode(
                    left=node.left,
                    right=new_right
                )

            return self.rotate_left(node)

        return node

    # Объединение двух деревьев
    def merge_nodes(
        self,
        left: RopeNode | None,
        right: RopeNode | None
    ) -> RopeNode | None:

        if left is None:
            return right

        if right is None:
            return left

        # Объединяем два маленьких листа
        if left.is_leaf() and right.is_leaf():
            if len(left.text) + len(right.text) <= MAX_LEAF_LEN:
                return RopeNode(
                    text=left.text + right.text
                )

        left_h = self.get_height(left)
        right_h = self.get_height(right)

        # Высоты отличаются не более чем на 1
        if abs(left_h - right_h) <= 1:
            return RopeNode(
                left=left,
                right=right
            )

        # Левое дерево выше
        if left_h > right_h:
            new_right = self.merge_nodes(
                left.right,
                right
            )

            new_root = RopeNode(
                left=left.left,
                right=new_right
            )

            return self.rebalance(new_root)

        # Правое дерево выше
        new_left = self.merge_nodes(
            left,
            right.left
        )

        new_root = RopeNode(
            left=new_left,
            right=right.right
        )

        return self.rebalance(new_root)

    # Разделение дерева
    def split_node(
        self,
        node: RopeNode | None,
        idx: int
    ) -> tuple:

        if node is None:
            return None, None

        if idx <= 0:
            return None, node

        if idx >= node.size:
            return node, None

        # Разделение листа
        if node.is_leaf():
            left_text = node.text[:idx]
            right_text = node.text[idx:]

            left_node = RopeNode(text=left_text) if left_text else None
            right_node = RopeNode(text=right_text) if right_text else None

            return left_node, right_node

        # Индекс находится в левом поддереве
        if idx < node.weight:
            left_part, right_part = self.split_node(
                node.left,
                idx
            )

            return (
                left_part,
                self.merge_nodes(right_part, node.right)
            )

        # Индекс находится в правом поддереве
        elif idx > node.weight:
            left_part, right_part = self.split_node(
                node.right,
                idx - node.weight
            )

            return (
                self.merge_nodes(node.left, left_part),
                right_part
            )

        # Индекс точно между поддеревьями
        else:
            return node.left, node.right

    # Публичные операции

    def concat(self, other: "Rope") -> "Rope":
        return Rope(
            self.merge_nodes(self.root, other.root)
        )

    def split(self, i: int) -> tuple:
        left_root, right_root = self.split_node(
            self.root,
            i
        )

        return Rope(left_root), Rope(right_root)

    def insert(self, i: int, s: str) -> "Rope":
        if not s:
            return Rope(self.root)

        left_rope, right_rope = self.split(i)
        middle_rope = Rope(s)

        return (
            left_rope
            .concat(middle_rope)
            .concat(right_rope)
        )

    def delete(self, i: int, k: int) -> "Rope":
        if k <= 0:
            return Rope(self.root)

        left_rope, temp_rope = self.split(i)
        _, right_rope = temp_rope.split(k)

        return left_rope.concat(right_rope)

    # Получение символа по индексу
    def index(self, i: int) -> str:
        if i < 0 or i >= self.root_size():
            raise IndexError("Index out of range")

        curr = self.root

        while curr is not None:
            if curr.is_leaf():
                return curr.text[i]

            if i < curr.weight:
                curr = curr.left
            else:
                i -= curr.weight
                curr = curr.right

        raise IndexError("Index out of range")

    def root_size(self) -> int:
        if self.root is None:
            return 0

        return self.root.size

    # Преобразование в строку
    def to_string(self, node: RopeNode | None) -> str:
        if node is None:
            return ""

        if node.is_leaf():
            return node.text

        return (
            self.to_string(node.left)
            + self.to_string(node.right)
        )

    def __str__(self) -> str:
        return self.to_string(self.root)


if __name__ == "__main__":
    rope = Rope(input().rstrip("\r\n"))

    q = int(input().strip())

    print(rope)

    for _ in range(q):
        parts = input().rstrip("\r\n").split("|")
        cmd = parts[0]

        if cmd == "concat":
            s = parts[1]
            rope = rope.concat(Rope(s))
            print(rope)

        elif cmd == "split":
            i = int(parts[1])
            prefix, suffix = rope.split(i)
            print(f"{prefix}|{suffix}")

        elif cmd == "index":
            i = int(parts[1])
            print(rope.index(i))

        elif cmd == "insert":
            i = int(parts[1])
            s = parts[2]
            rope = rope.insert(i, s)
            print(rope)

        elif cmd == "delete":
            i = int(parts[1])
            k = int(parts[2])
            rope = rope.delete(i, k)
            print(rope)
