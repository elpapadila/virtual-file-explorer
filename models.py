class FSNode:
    _id_counter = 1

    def __init__(self, name: str, node_type: str, size: int = 0, target_path: str = None):
        self.node_id = FSNode._id_counter
        FSNode._id_counter += 1

        self.name = name
        self.node_type = node_type      
        self.size = size                
        self.target_path = target_path 

        self.children_bst = None       
        self.parent = None             
        self.full_path = ""             

    def __repr__(self) -> str:
        return f"FSNode(id={self.node_id}, name='{self.name}', type='{self.node_type}', size={self.size})"