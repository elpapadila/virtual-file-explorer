class HashNode:
    def __init__(self, key: str, value):
        self.key = key
        self.value = value
        self.next = None


class CustomHashTable:
    def __init__(self, initial_capacity: int = 16):
        self.capacity = initial_capacity
        self.size = 0
        self.buckets = [None] * self.capacity
        self.load_factor_threshold = 0.75

    def _hash(self, key: str) -> int:
        hash_val = 0
        p = 31
        for char in key:
            hash_val = (hash_val * p + ord(char)) % self.capacity
        return hash_val

    def _resize(self):
        old_buckets = self.buckets
        self.capacity *= 2
        self.buckets = [None] * self.capacity
        self.size = 0

        for head in old_buckets:
            curr = head
            while curr:
                self.insert(curr.key, curr.value)
                curr = curr.next

    def insert(self, key: str, value):
        idx = self._hash(key)
        curr = self.buckets[idx]

        # Cek apakah key sudah ada; jika ada, cukup perbarui valuenya tanpa resize
        while curr:
            if curr.key == key:
                curr.value = value
                return
            curr = curr.next

        # Cek load factor sebelum menambah node baru
        if (self.size + 1) / self.capacity > self.load_factor_threshold:
            self._resize()
            idx = self._hash(key)

        new_node = HashNode(key, value)
        new_node.next = self.buckets[idx]
        self.buckets[idx] = new_node
        self.size += 1

    def get(self, key: str):
        idx = self._hash(key)
        curr = self.buckets[idx]
        while curr:
            if curr.key == key:
                return curr.value
            curr = curr.next
        return None

    def delete(self, key: str) -> bool:
        idx = self._hash(key)
        curr = self.buckets[idx]
        prev = None

        while curr:
            if curr.key == key:
                if prev:
                    prev.next = curr.next
                else:
                    self.buckets[idx] = curr.next
                self.size -= 1
                return True
            prev = curr
            curr = curr.next
        return False


if __name__ == "__main__":
    ht = CustomHashTable(initial_capacity=4)
    # Threshold = 4 * 0.75 = 3. Memasukkan 4 item akan memicu resize ke kapasitas 8.
    ht.insert("/a.txt", "NodeA")
    ht.insert("/b.txt", "NodeB")
    ht.insert("/c.txt", "NodeC")
    assert ht.capacity == 4

    # Update key lama saat di ambang batas tidak boleh memicu resize
    ht.insert("/a.txt", "NodeA_Updated")
    assert ht.capacity == 4
    assert ht.get("/a.txt") == "NodeA_Updated"

    # Insert item ke-4 memicu resize ke 8
    ht.insert("/d.txt", "NodeD")
    assert ht.capacity == 8
    assert ht.size == 4
    assert ht.get("/b.txt") == "NodeB"

    # Tes delete & lookup
    assert ht.delete("/b.txt") is True
    assert ht.get("/b.txt") is None
    assert ht.delete("/tidak_ada.txt") is False
    assert ht.size == 3
    print("Semua unit test CustomHashTable berhasil!")