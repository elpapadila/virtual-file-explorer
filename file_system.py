from models import FSNode
from data_structures.hash_table import CustomHashTable
from data_structures.bst import CustomBST
from data_structures.btree import CustomBTree
from data_structures.graph import CustomDirectedGraph


class VirtualFileSystem:
    def __init__(self, btree_order: int = 16):
        self.hash_table = CustomHashTable()
        self.size_btree = CustomBTree(order=btree_order)
        self.graph = CustomDirectedGraph()

        # Inisialisasi direktori root "/"
        self.root = FSNode(name="/", node_type="folder", size=0)
        self.root.parent = None
        self.root.full_path = "/"
        self.root.children_bst = CustomBST()

        self.hash_table.insert("/", self.root)
        self.graph.add_vertex(self.root.node_id)
        self.current_dir = self.root

    def _resolve_path(self, raw_path: str) -> str:
        """Mengubah path relatif (., .., nama) menjadi path absolut bersih."""
        if not raw_path or raw_path == ".":
            return self.current_dir.full_path

        if raw_path.startswith("/"):
            parts = raw_path.split("/")
        else:
            base_parts = self.current_dir.full_path.split("/")
            parts = base_parts + raw_path.split("/")

        stack = []
        for part in parts:
            if part == "" or part == ".":
                continue
            elif part == "..":
                if stack:
                    stack.pop()
            else:
                stack.append(part)

        return "/" + "/".join(stack)

    def _split_parent_and_name(self, raw_path: str):
        """Memisahkan path target menjadi (node_folder_induk, nama_item_baru)."""
        abs_path = self._resolve_path(raw_path)
        if abs_path == "/":
            return None, "/"

        idx = abs_path.rfind("/")
        parent_path = abs_path[:idx] if idx > 0 else "/"
        item_name = abs_path[idx + 1:]

        parent_node = self.hash_table.get(parent_path)
        return parent_node, item_name

    def _build_child_path(self, parent_node: FSNode, child_name: str) -> str:
        if parent_node.full_path == "/":
            return f"/{child_name}"
        return f"{parent_node.full_path}/{child_name}"

    def pwd(self) -> str:
        return self.current_dir.full_path

    def cd(self, raw_path: str = "/") -> str:
        target_path = self._resolve_path(raw_path)
        target_node = self.hash_table.get(target_path)

        if target_node is None:
            return f"Error: Direktori '{raw_path}' tidak ditemukan."

        visited_links = set()
        while target_node.node_type == "symlink":
            if target_node.node_id in visited_links:
                return f"Error: Terdeteksi siklus symlink pada '{raw_path}'."
            visited_links.add(target_node.node_id)
            target_node = self.hash_table.get(target_node.target_path)
            if target_node is None:
                return f"Error: Symlink rusak (broken link) pada '{raw_path}'."

        if target_node.node_type != "folder":
            return f"Error: '{raw_path}' bukan merupakan direktori."

        self.current_dir = target_node
        return ""

    def mkdir(self, raw_path: str) -> str:
        parent_node, dir_name = self._split_parent_and_name(raw_path)
        if parent_node is None or parent_node.node_type != "folder":
            return f"Error: Direktori induk untuk '{raw_path}' tidak valid."
        if not dir_name:
            return "Error: Nama direktori tidak boleh kosong."

        new_path = self._build_child_path(parent_node, dir_name)
        if self.hash_table.get(new_path) is not None:
            return f"Error: '{dir_name}' sudah ada di '{parent_node.full_path}'."

        new_dir = FSNode(name=dir_name, node_type="folder", size=0)
        new_dir.parent = parent_node
        new_dir.full_path = new_path
        new_dir.children_bst = CustomBST()

        parent_node.children_bst.insert(new_dir)
        self.hash_table.insert(new_path, new_dir)
        self.graph.add_vertex(new_dir.node_id)
        self.graph.add_edge(parent_node.node_id, new_dir, edge_type="containment")
        return f"Direktori '{new_path}' berhasil dibuat."

    def touch(self, raw_path: str, size: int = 0) -> str:
        if size < 0:
            return "Error: Ukuran file tidak boleh negatif."

        parent_node, file_name = self._split_parent_and_name(raw_path)
        if parent_node is None or parent_node.node_type != "folder":
            return f"Error: Direktori induk untuk '{raw_path}' tidak valid."
        if not file_name:
            return "Error: Nama file tidak boleh kosong."

        new_path = self._build_child_path(parent_node, file_name)
        if self.hash_table.get(new_path) is not None:
            return f"Error: '{file_name}' sudah ada di '{parent_node.full_path}'."

        new_file = FSNode(name=file_name, node_type="file", size=size)
        new_file.parent = parent_node
        new_file.full_path = new_path

        parent_node.children_bst.insert(new_file)
        self.hash_table.insert(new_path, new_file)
        self.size_btree.insert(new_file)
        self.graph.add_vertex(new_file.node_id)
        self.graph.add_edge(parent_node.node_id, new_file, edge_type="containment")
        return f"File '{new_path}' ({size} B) berhasil dibuat."

    def ln(self, target_raw: str, link_raw: str) -> str:
        """Membuat symbolic link: ln -s <target_path> <link_name>."""
        target_abs = self._resolve_path(target_raw)
        target_node = self.hash_table.get(target_abs)

        parent_node, link_name = self._split_parent_and_name(link_raw)
        if parent_node is None or parent_node.node_type != "folder":
            return f"Error: Direktori induk untuk '{link_raw}' tidak valid."
        if not link_name:
            return "Error: Nama symlink tidak boleh kosong."

        link_path = self._build_child_path(parent_node, link_name)
        if self.hash_table.get(link_path) is not None:
            return f"Error: '{link_name}' sudah ada di '{parent_node.full_path}'."

        link_node = FSNode(
            name=link_name,
            node_type="symlink",
            size=0,
            target_path=target_abs,
        )
        link_node.parent = parent_node
        link_node.full_path = link_path

        parent_node.children_bst.insert(link_node)
        self.hash_table.insert(link_path, link_node)
        self.graph.add_vertex(link_node.node_id)
        self.graph.add_edge(parent_node.node_id, link_node, edge_type="containment")

        if target_node is not None:
            self.graph.add_edge(link_node.node_id, target_node, edge_type="symlink")
            return f"Symlink '{link_path}' -> '{target_abs}' berhasil dibuat."
        return f"Symlink '{link_path}' -> '{target_abs}' dibuat (peringatan: target belum ada / [BROKEN])."

    def ls(self, raw_path: str = ".") -> str:
        target_path = self._resolve_path(raw_path)
        node = self.hash_table.get(target_path)

        if node is None:
            return f"Error: '{raw_path}' tidak ditemukan."

        if node.node_type == "symlink":
            resolved = self.hash_table.get(node.target_path)
            if resolved is None:
                return f"{node.name} -> {node.target_path} [BROKEN]"
            node = resolved

        if node.node_type == "file":
            return f"{node.name} ({node.size} B)"

        children = node.children_bst.inorder_traversal()
        if not children:
            return "(direktori kosong)"

        lines = []
        for child in children:
            if child.node_type == "folder":
                lines.append(f"[DIR]  {child.name}/")
            elif child.node_type == "file":
                lines.append(f"[FILE] {child.name} ({child.size} B)")
            elif child.node_type == "symlink":
                target_exists = self.hash_table.get(child.target_path) is not None
                status = "" if target_exists else " [BROKEN]"
                lines.append(f"[LINK] {child.name} -> {child.target_path}{status}")
        return "\n".join(lines)

    def stat(self, raw_path: str) -> str:
        target_path = self._resolve_path(raw_path)
        node = self.hash_table.get(target_path)
        if node is None:
            return f"Error: '{raw_path}' tidak ditemukan."

        info = [
            f"Name      : {node.name}",
            f"Full Path : {node.full_path}",
            f"Type      : {node.node_type}",
            f"Node ID   : {node.node_id}",
            f"Size      : {node.size} B",
        ]
        if node.node_type == "symlink":
            target_node = self.hash_table.get(node.target_path)
            status = "VALID" if target_node is not None else "BROKEN"
            info.append(f"Target    : {node.target_path} [{status}]")
        return "\n".join(info)

    def rm(self, raw_path: str) -> str:
        abs_path = self._resolve_path(raw_path)
        if abs_path == "/":
            return "Error: Direktori root '/' tidak dapat dihapus."

        node = self.hash_table.get(abs_path)
        if node is None:
            return f"Error: '{raw_path}' tidak ditemukan."

        if node.node_type == "folder":
            children = node.children_bst.inorder_traversal()
            if children:
                return f"Error: Direktori '{abs_path}' tidak kosong. Kosongkan isinya terlebih dahulu."

        parent_node = node.parent
        if parent_node is not None:
            parent_node.children_bst.delete(node.name)

        self.hash_table.delete(abs_path)
        if node.node_type == "file":
            self.size_btree.delete(node)

        self.graph.remove_vertex(node.node_id)
        return f"'{abs_path}' berhasil dihapus."

    def find_by_size(self, min_size: int, max_size: int) -> str:
        if min_size > max_size:
            return "Error: Ukuran minimum tidak boleh lebih besar dari ukuran maksimum."

        matches = self.size_btree.range_search(min_size, max_size)
        if not matches:
            return f"Tidak ditemukan file dalam rentang {min_size}..{max_size} B (visited nodes: {self.size_btree.visited_nodes})."

        lines = [
            f"Ditemukan {len(matches)} file ({min_size}..{max_size} B) | B-Tree visited nodes: {self.size_btree.visited_nodes}:"
        ]
        for f in matches:
            lines.append(f"  - {f.full_path} ({f.size} B)")
        return "\n".join(lines)

    def tree(self, raw_path: str = ".", follow_links: bool = False) -> str:
        start_path = self._resolve_path(raw_path)
        start_node = self.hash_table.get(start_path)
        if start_node is None:
            return f"Error: '{raw_path}' tidak ditemukan."

        lines = [start_node.full_path]
        active_path_ids = {start_node.node_id}
        self._build_tree_lines(start_node, "", follow_links, active_path_ids, lines)
        return "\n".join(lines)

    def _build_tree_lines(
        self,
        node: FSNode,
        prefix: str,
        follow_links: bool,
        active_path_ids: set,
        lines: list,
    ):
        if node.node_type != "folder" or node.children_bst is None:
            return

        children = node.children_bst.inorder_traversal()
        for idx, child in enumerate(children):
            is_last = idx == len(children) - 1
            connector = "└── " if is_last else "├── "
            next_prefix = prefix + ("    " if is_last else "│   ")

            if child.node_type == "folder":
                lines.append(f"{prefix}{connector}{child.name}/")
                if child.node_id in active_path_ids:
                    lines.append(f"{next_prefix}[CYCLE DETECTED]")
                else:
                    active_path_ids.add(child.node_id)
                    self._build_tree_lines(child, next_prefix, follow_links, active_path_ids, lines)
                    active_path_ids.remove(child.node_id)

            elif child.node_type == "file":
                lines.append(f"{prefix}{connector}{child.name} ({child.size} B)")

            elif child.node_type == "symlink":
                target_node = self.hash_table.get(child.target_path)
                if target_node is None:
                    lines.append(f"{prefix}{connector}{child.name} -> {child.target_path} [BROKEN]")
                elif not follow_links:
                    lines.append(f"{prefix}{connector}{child.name} -> {child.target_path}")
                else:
                    if target_node.node_id in active_path_ids:
                        lines.append(
                            f"{prefix}{connector}{child.name} -> {child.target_path} [CYCLE DETECTED]"
                        )
                    else:
                        lines.append(f"{prefix}{connector}{child.name} -> {child.target_path}")
                        if target_node.node_type == "folder":
                            active_path_ids.add(target_node.node_id)
                            self._build_tree_lines(
                                target_node, next_prefix, follow_links, active_path_ids, lines
                            )
                            active_path_ids.remove(target_node.node_id)