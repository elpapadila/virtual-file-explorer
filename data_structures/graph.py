class GraphEdge:
    def __init__(self, target_node, edge_type: str):
        self.target = target_node
        self.edge_type = edge_type  # 'containment' atau 'symlink'


class CustomDirectedGraph:
    def __init__(self):
        # Menggunakan list of tuples: [(node_id, [GraphEdge, ...])] tanpa dict bawaan
        self.adj_list = []

    def _find_vertex_index(self, node_id: int) -> int:
        for i, (v_id, _) in enumerate(self.adj_list):
            if v_id == node_id:
                return i
        return -1

    def add_vertex(self, node_id: int):
        if self._find_vertex_index(node_id) == -1:
            self.adj_list.append((node_id, []))

    def add_edge(self, from_id: int, to_node, edge_type: str):
        self.add_vertex(from_id)
        self.add_vertex(to_node.node_id)
        idx = self._find_vertex_index(from_id)
        self.adj_list[idx][1].append(GraphEdge(to_node, edge_type))

    def get_edges(self, from_id: int) -> list:
        idx = self._find_vertex_index(from_id)
        if idx != -1:
            return self.adj_list[idx][1]
        return []

    def remove_edge(self, from_id: int, to_id: int):
        idx = self._find_vertex_index(from_id)
        if idx != -1:
            edges = self.adj_list[idx][1]
            self.adj_list[idx] = (from_id, [e for e in edges if e.target.node_id != to_id])

    def remove_vertex(self, node_id: int):
        idx = self._find_vertex_index(node_id)
        if idx != -1:
            self.adj_list.pop(idx)
        # Bersihkan semua incoming edge yang mengarah ke node yang dihapus
        for i, (v_id, edges) in enumerate(self.adj_list):
            self.adj_list[i] = (v_id, [e for e in edges if e.target.node_id != node_id])


if __name__ == "__main__":
    class DummyNode:
        def __init__(self, node_id, name):
            self.node_id = node_id
            self.name = name

    root = DummyNode(1, "/")
    folder_a = DummyNode(2, "a")
    link_loop = DummyNode(3, "loop")

    g = CustomDirectedGraph()
    g.add_edge(root.node_id, folder_a, "containment")
    g.add_edge(folder_a.node_id, link_loop, "containment")
    g.add_edge(link_loop.node_id, root, "symlink")  # Membentuk cycle

    assert len(g.get_edges(folder_a.node_id)) == 1
    assert g.get_edges(link_loop.node_id)[0].edge_type == "symlink"

    # Hapus vertex root -> incoming edge dari link_loop otomatis bersih
    g.remove_vertex(root.node_id)
    assert len(g.get_edges(link_loop.node_id)) == 0
    print("Semua unit test CustomDirectedGraph berhasil!")