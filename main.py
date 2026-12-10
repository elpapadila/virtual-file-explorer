import shlex
from file_system import VirtualFileSystem


def parse_size_range(range_str: str):
    """Mengurai format '<min>..<max>' menjadi tuple integer (min_size, max_size)."""
    if ".." not in range_str:
        raise ValueError("Format rentang harus '<min>..<max>' (contoh: 50..200).")

    parts = range_str.split("..")
    if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
        raise ValueError("Format rentang tidak valid. Gunakan '<min>..<max>'.")

    min_size = int(parts[0].strip())
    max_size = int(parts[1].strip())

    if min_size < 0 or max_size < 0:
        raise ValueError("Ukuran file tidak boleh negatif.")

    return min_size, max_size


def print_help():
    print(
        """Daftar Perintah Virtual File Explorer:
  pwd                                 Tampilkan direktori aktif saat ini
  cd <path>                           Pindah direktori (mendukung ., .., dan path absolut)
  ls [path]                           Tampilkan isi direktori terurut secara alfabetis
  mkdir <path>                        Buat direktori baru
  touch <path> [--size <angka>]       Buat file baru dengan ukuran opsional (default: 0)
  ln -s <target_path> <link_path>     Buat symbolic link menuju file atau direktori
  stat <path>                         Tampilkan metadata lengkap node
  rm <path>                           Hapus file, symlink, atau direktori kosong
  find --size <min>..<max>            Cari file dalam rentang ukuran menggunakan B-Tree
  tree [path] [--follow-links]        Tampilkan struktur pohon direktori
  help                                Tampilkan daftar perintah ini
  exit / quit                         Keluar dari program"""
    )


def main():
    vfs = VirtualFileSystem(btree_order=16)
    print("=== Virtual File Explorer CLI ===")
    print("Ketik 'help' untuk melihat daftar perintah atau 'exit' untuk keluar.\n")

    while True:
        try:
            raw_input = input(f"vfs:{vfs.pwd()}$ ").strip()
            if not raw_input:
                continue

            tokens = shlex.split(raw_input)
            cmd = tokens[0].lower()
            args = tokens[1:]

            if cmd in ("exit", "quit"):
                print("Keluar dari Virtual File Explorer.")
                break

            elif cmd == "help":
                print_help()

            elif cmd == "pwd":
                print(vfs.pwd())

            elif cmd == "cd":
                if len(args) > 1:
                    print("Usage: cd <path>")
                else:
                    target = args[0] if args else "/"
                    err = vfs.cd(target)
                    if err:
                        print(err)

            elif cmd == "ls":
                if len(args) > 1:
                    print("Usage: ls [path]")
                else:
                    target = args[0] if args else "."
                    print(vfs.ls(target))

            elif cmd == "mkdir":
                if len(args) != 1:
                    print("Usage: mkdir <path>")
                else:
                    print(vfs.mkdir(args[0]))

            elif cmd == "touch":
                if len(args) == 1:
                    print(vfs.touch(args[0], size=0))
                elif len(args) == 3 and args[1] == "--size":
                    try:
                        size_val = int(args[2])
                        print(vfs.touch(args[0], size=size_val))
                    except ValueError:
                        print("Error: Nilai '--size' harus berupa bilangan bulat.")
                else:
                    print("Usage: touch <path> [--size <angka>]")

            elif cmd == "ln":
                if len(args) == 3 and args[0] == "-s":
                    print(vfs.ln(args[1], args[2]))
                else:
                    print("Usage: ln -s <target_path> <link_path>")

            elif cmd == "stat":
                if len(args) != 1:
                    print("Usage: stat <path>")
                else:
                    print(vfs.stat(args[0]))

            elif cmd == "rm":
                if len(args) != 1:
                    print("Usage: rm <path>")
                else:
                    print(vfs.rm(args[0]))

            elif cmd == "find":
                if len(args) == 2 and args[0] == "--size":
                    try:
                        min_s, max_s = parse_size_range(args[1])
                        print(vfs.find_by_size(min_s, max_s))
                    except ValueError as e:
                        print(f"Error: {e}")
                else:
                    print("Usage: find --size <min>..<max>")

            elif cmd == "tree":
                follow = "--follow-links" in args
                path_args = [a for a in args if a != "--follow-links"]
                if len(path_args) > 1:
                    print("Usage: tree [path] [--follow-links]")
                else:
                    target = path_args[0] if path_args else "."
                    print(vfs.tree(target, follow_links=follow))

            else:
                print(f"Perintah '{cmd}' tidak dikenali. Ketik 'help' untuk bantuan.")

        except ValueError as parse_err:
            print(f"Error parsing input: {parse_err}")
        except KeyboardInterrupt:
            print("\nGunakan perintah 'exit' untuk keluar.")
        except EOFError:
            print("\nKeluar dari Virtual File Explorer.")
            break


if __name__ == "__main__":
    main()