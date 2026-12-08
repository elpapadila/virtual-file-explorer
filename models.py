class FSNode:
    _id_counter = 1

    def __init__(self, name: str, node_type: str, size: int = 0, target_path: str = None):
        self.node_id = FSNode._id_counter
        FSNode._id_counter += 1

        self.name = name
        self.node_type = node_type      # 'folder', 'file', atau 'symlink'
        self.size = size                # 0 untuk folder/symlink, >= 0 untuk file
        self.target_path = target_path  # Khusus symlink (path tujuan)

        self.children_bst = None        # Nanti diisi objek CustomBST jika node_type == 'folder'
        self.parent = None              # Referensi ke FSNode induk
        self.full_path = ""             # Path lengkap (misal: '/dokumen/tugas.pdf')

    def __repr__(self) -> str:
        return f"FSNode(id={self.node_id}, name='{self.name}', type='{self.node_type}', size={self.size})"