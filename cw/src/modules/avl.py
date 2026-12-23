class Node:
    def __init__(self, name: str, price: int):
        self.name = name
        self.price = price
        self.height = 1
        self.left = None
        self.right = None


class AVLTree:
    def __init__(self):
        self.root = None

    def _get_height(self, node: Node):
        """Возвращает высоту узла."""
        if node is None:
            return 0
        return node.height

    def _get_balance(self, node: Node):
        """Возвращает балансировочный фактор узла."""
        if node is None:
            return 0
        return self._get_height(node.left) - self._get_height(node.right)

    def _rotate_right(self, y: Node):
        """Выполняет правый поворот."""
        x = y.left
        subtree = x.right
        # Выполняем поворот
        x.right = y
        y.left = subtree
        # Обновляем высоты
        y.height = 1 + max(self._get_height(y.left), self._get_height(y.right))
        x.height = 1 + max(self._get_height(x.left), self._get_height(x.right))
        return x

    def _rotate_left(self, x: Node):
        """Выполняет левый поворот."""
        y = x.right
        subtree = y.left
        # Выполняем поворот
        y.left = x
        x.right = subtree
        # Обновляем высоты
        x.height = 1 + max(self._get_height(x.left), self._get_height(x.right))
        y.height = 1 + max(self._get_height(y.left),self._get_height(y.right))
        return y

    def _rebalance(self, node: Node):
        """Восстанавливает AVL-баланс узла."""
        # Пересчитываем высоту
        node.height = 1 + max(self._get_height(node.left), self._get_height(node.right))
        balance = self._get_balance(node)

        # Случай LL или LR
        if balance > 1:
            # Случай LR
            if self._get_balance(node.left) < 0:
                node.left = self._rotate_left(node.left)
            # Случай LL
            return self._rotate_right(node)

        # Случай RR или RL
        if balance < -1:
            # Случай RL
            if self._get_balance(node.right) > 0:
                node.right = self._rotate_right(node.right)
            # Случай RR
            return self._rotate_left(node)

        return node

    def _put(self, node: Node | None, name: str, price: int):
        """Рекурсивно добавляет или обновляет тариф."""
        if node is None:
            return Node(name, price)

        # Ищем место вставки
        if name < node.name:
            node.left = self._put(node.left, name, price)
        elif name > node.name:
            node.right = self._put(node.right, name, price)
        else:
            # Если такой тариф уже существует
            node.price = price
            return node

        return self._rebalance(node)

    def put(self, name: str, price: int):
        """Добавляет тариф."""
        self.root = self._put(self.root, name, price)

    def get(self, name: str):
        """Получает цену."""
        current = self.root

        while current is not None:
            if name < current.name:
                current = current.left
            elif name > current.name:
                current = current.right
            else:
                return current.price

        return None

    def _pop_min(self, node: Node):
        """Удаляет минимальный узел."""
        # Если слева нет узла, текущий узел минимальный
        if node.left is None:
            return node.right, node.name, node.price

        # Продолжаем искать минимальный узел слева
        node.left, min_name, min_price = self._pop_min(node.left)

        return self._rebalance(node), min_name, min_price

    def _delete(self, node: Node | None, name: str):
        """Удаляет узел."""
        if node is None:
            return None, False

        if name < node.name:
            node.left, deleted = self._delete(node.left, name)
        elif name > node.name:
            node.right, deleted = self._delete(node.right, name)
        else:
            # Случай 1: нет левого ребёнка
            if node.left is None:
                return node.right, True
            # Случай 2: нет правого ребёнка
            if node.right is None:
                return node.left, True
            # Случай 3: есть оба ребёнка.
            node.right, min_name, min_price = self._pop_min(node.right)
            # Заменяем данные удаляемого узла данными преемника.
            node.name = min_name
            node.price = min_price
            deleted = True

        if not deleted:
            return node, False

        return self._rebalance(node), True

    def delete(self, name: str):
        """Удаляет тариф."""
        self.root, deleted = self._delete(self.root, name)
        return deleted

    def _count_range(self, node: Node | None, lo: str, hi: str):
        """Рекурсивно подсчитывает количество тарифов в диапазоне."""
        if node is None:
            return 0

        if node.name < lo:
            return self._count_range(node.right, lo, hi)
        if node.name > hi:
            return self._count_range(node.left, lo, hi)

        return 1 + self._count_range(node.left, lo, hi) + self._count_range(node.right, lo, hi)

    def count_range(self, lo, hi):
        """Возвращает количество тарифов в диапазоне."""
        return self._count_range(self.root, lo, hi)

    def _iter_range(self, node: Node | None, lo: str, hi: str):
        """Выполняет inorder обход и выдаёт тарифы в диапазоне."""
        if node is None:
            return

        if node.name >= lo:
            yield from self._iter_range(node.left, lo, hi)
        if lo <= node.name <= hi:
            yield node.name, node.price
        if node.name <= hi:
            yield from self._iter_range(node.right, lo, hi)

    def range(self, lo, hi):
        """Возращает тарифы в диапазоне."""
        return self._iter_range(self.root, lo, hi)

    def lower(self, name):
        """Возвращает наименьшее сохраненное имя, которое не меньше name."""
        current = self.root
        result = None

        while current is not None:
            if current.name >= name:
                result = current
                current = current.left
            else:
                current = current.right

        if result is None:
            return None

        return result.name, result.price

    def _collect_prefix(self, node: Node | None, prefix: str, result):
        """Собирает все тарифы с заданным префиксом."""
        if node is None:
            return

        self._collect_prefix(node.left, prefix, result)

        if node.name.startswith(prefix):
            result.append((node.name, node.price))

        self._collect_prefix(node.right, prefix, result)

    def rekey8(self, old_prefix, new_prefix):
        if old_prefix == new_prefix:
            return 0, None

        items = []
        self._collect_prefix(self.root, old_prefix, items)

        if not items:
            return 0, None

        renamed = [
            (new_prefix + name[len(old_prefix):], price)
            for name, price in items
        ]

        for name, price in renamed:
            if len(name) > 64:
                return 0, "RANGE"

        for name, price in items:
            self.delete(name)

        for name, price in renamed:
            self.put(name, price)

        return len(items), None

    def rekey9(self, old_prefix, new_prefix):
        if old_prefix == new_prefix:
            return 0, None

        items = []
        self._collect_prefix(self.root, old_prefix, items)

        if not items:
            return 0, None

        renamed = [
            (new_prefix + name[len(old_prefix):], price)
            for name, price in items
        ]

        for name, price in renamed:
            if len(name) > 64:
                return 0, "RANGE"

        old_names = {name for name, price in items}
        new_names = {name for name, price in renamed}

        for name in new_names:
            if name not in old_names and self.get(name) is not None:
                return 0, "EXISTS"

        for name, price in items:
            self.delete(name)

        for name, price in renamed:
            self.put(name, price)

        return len(items), None