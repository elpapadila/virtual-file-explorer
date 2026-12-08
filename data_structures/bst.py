class BSTNode:
    def __init__(self, fs_node):
        self.key = fs_node.name
        self.data = fs_node
        self.left = None
        self.right = None


class CustomBST:
    def __init__(self):
        self.root = None
        self.visited_count = 0

    def reset_metrics(self):
        self.visited_count = 0

    def insert(self, fs_node) -> bool:
        new_node = BSTNode(fs_node)
        if not self.root:
            self.root = new_node
            return True

        curr = self.root
        while True:
            if fs_node.name == curr.key:
                return False  # Tolak nama duplikat
            elif fs_node.name < curr.key:
                if curr.left is None:
                    curr.left = new_node
                    return True
                curr = curr.left
            else:
                if curr.right is None:
                    curr.right = new_node
                    return True
                curr = curr.right

    def search(self, name: str):
        self.reset_metrics()
        curr = self.root
        while curr is not None:
            self.visited_count += 1
            if name == curr.key:
                return curr.data
            elif name < curr.key:
                curr = curr.left
            else:
                curr = curr.right
        return None

    def delete(self, name: str) -> bool:
        curr = self.root
        parent = None

        while curr is not None and curr.key != name:
            parent = curr
            if name < curr.key:
                curr = curr.left
            else:
                curr = curr.right

        if curr is None:
            return False

        # Kasus 1 & 2: Node memiliki 0 atau 1 anak
        if curr.left is None or curr.right is None:
            replacement = curr.right if curr.left is None else curr.left
            if parent is None:
                self.root = replacement
            elif parent.left == curr:
                parent.left = replacement
            else:
                parent.right = replacement
        else:
            # Kasus 3: Node memiliki 2 anak (cari inorder successor)
            succ_parent = curr
            succ = curr.right
            while succ.left is not None:
                succ_parent = succ
                succ = succ.left

            curr.key = succ.key
            curr.data = succ.data

            if succ_parent.left == succ:
                succ_parent.left = succ.right
            else:
                succ_parent.right = succ.right

        return True

    def inorder_traversal(self) -> list:
        result = []
        stack = []
        curr = self.root

        while curr is not None or stack:
            while curr is not None:
                stack.append(curr)
                curr = curr.left
            curr = stack.pop()
            result.append(curr.data)
            curr = curr.right

        return result

    def get_height(self) -> int:
        if self.root is None:
            return 0
        queue = [self.root]
        height = 0
        while queue:
            level_size = len(queue)
            for _ in range(level_size):
                node = queue.pop(0)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            height += 1
        return height


if __name__ == "__main__":
    class DummyNode:
        def __init__(self, name):
            self.name = name

    bst = CustomBST()
    # 1. Uji 1.000 insert terurut (tidak boleh RecursionError)
    for i in range(1000):
        assert bst.insert(DummyNode(f"file_{i:04d}.txt")) is True
    assert bst.insert(DummyNode("file_0000.txt")) is False
    assert bst.get_height() == 1000
    assert len(bst.inorder_traversal()) == 1000
    assert bst.search("file_0999.txt").name == "file_0999.txt"
    assert bst.visited_count == 1000

    # 2. Uji kasus delete (0 anak, 1 anak, 2 anak)
    bst2 = CustomBST()
    for name in ["m", "e", "t", "c", "g", "p", "w"]:
        bst2.insert(DummyNode(name))

    assert bst2.delete("c") is True   # 0 anak (leaf)
    assert bst2.delete("m") is True   # 2 anak (root diganti successor 'p')
    assert bst2.root.key == "p"
    assert [n.name for n in bst2.inorder_traversal()] == ["e", "g", "p", "t", "w"]
    assert bst2.delete("z") is False  # Tidak ditemukan
    print("Semua unit test CustomBST berhasil!")