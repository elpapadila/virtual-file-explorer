from models import FSNode


class BTreeNode:
    def __init__(self, is_leaf: bool = True):
        self.keys = []     
        self.values = []    
        self.children = []  
        self.is_leaf = is_leaf


class CustomBTree:
    def __init__(self, order: int = 3):
        if order < 3:
            raise ValueError("Order B-Tree minimal harus 3.")
        self.root = BTreeNode(is_leaf=True)
        self.order = order
        self.max_keys = order - 1
        self.visited_nodes = 0
        self.deleted_ids = []  

    def split_child(self, parent: BTreeNode, i: int):
        full_child = parent.children[i]
        new_child = BTreeNode(is_leaf=full_child.is_leaf)

        mid_index = len(full_child.keys) // 2
        mid_key = full_child.keys[mid_index]
        mid_val = full_child.values[mid_index]

        new_child.keys = full_child.keys[mid_index + 1:]
        new_child.values = full_child.values[mid_index + 1:]

        full_child.keys = full_child.keys[:mid_index]
        full_child.values = full_child.values[:mid_index]

        if not full_child.is_leaf:
            new_child.children = full_child.children[mid_index + 1:]
            full_child.children = full_child.children[:mid_index + 1]

        parent.keys.insert(i, mid_key)
        parent.values.insert(i, mid_val)
        parent.children.insert(i + 1, new_child)

    def insert(self, fs_node: FSNode):
        
        if fs_node.node_id in self.deleted_ids:
            self.deleted_ids.remove(fs_node.node_id)

        key = (fs_node.size, fs_node.node_id)
        self._insert_recursive(self.root, key, fs_node)

        if len(self.root.keys) > self.max_keys:
            new_root = BTreeNode(is_leaf=False)
            new_root.children.append(self.root)
            self.split_child(new_root, 0)
            self.root = new_root

    def _insert_recursive(self, node: BTreeNode, key: tuple, fs_node: FSNode):
        i = len(node.keys) - 1

        if node.is_leaf:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            node.keys.insert(i + 1, key)
            node.values.insert(i + 1, fs_node)
        else:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            self._insert_recursive(node.children[i], key, fs_node)

            if len(node.children[i].keys) > self.max_keys:
                self.split_child(node, i)

    def delete(self, fs_node: FSNode):
        
        if fs_node.node_id not in self.deleted_ids:
            self.deleted_ids.append(fs_node.node_id)

    def range_search(self, min_size: int, max_size: int) -> list:
        
        self.visited_nodes = 0
        results = []
        if len(self.root.keys) > 0:
            self._range_search_recursive(self.root, min_size, max_size, results)
        return results

    def _range_search_recursive(self, node: BTreeNode, min_size: int, max_size: int, results: list):
        self.visited_nodes += 1
        num_keys = len(node.keys)

        for i in range(num_keys):
            curr_size, curr_id = node.keys[i]

            if not node.is_leaf and min_size <= curr_size:
                self._range_search_recursive(node.children[i], min_size, max_size, results)

            if min_size <= curr_size <= max_size:
                if curr_id not in self.deleted_ids:
                    results.append(node.values[i])

            if curr_size > max_size:
                return

        if not node.is_leaf and num_keys > 0:
            last_size = node.keys[-1][0]
            if max_size >= last_size:
                self._range_search_recursive(node.children[num_keys], min_size, max_size, results)


if __name__ == "__main__":
    
    for test_order in [3, 16, 128]:
        bt = CustomBTree(order=test_order)
        files = [FSNode(f"file_{idx}.txt", "file", size=idx * 10) for idx in range(1, 21)]
        for f in files:
            bt.insert(f)

        bt.delete(files[4])  
        found = bt.range_search(30, 70)
        found_names = [f.name for f in found]
        print(f"Order {test_order} | Hasil find 30..70: {found_names} | Visited nodes: {bt.visited_nodes}")