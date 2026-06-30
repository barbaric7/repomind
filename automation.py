import argparse
from pathlib import Path


def create_directories(root: Path, names):
    created = []
    for name in names:
        path = root / name
        path.mkdir(parents=True, exist_ok=True)
        created.append(path)
    return created


def create_or_modify_file(path: Path, content: str = "", append: bool = False):
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = "a" if append else "w"
    with path.open(mode, encoding="utf-8") as f:
        f.write(content)
    return path


def interactive_mode(root: Path, default_dirs):
    print("Interactive mode: create folders and files.")
    create_default = input(f"Create default folders {', '.join(default_dirs)}? [Y/n]: ").strip().lower()
    if create_default not in ("n", "no"):
        for folder in create_directories(root, default_dirs):
            print(f"Created folder: {folder}")

    while True:
        file_path = input("Enter relative file path to create/modify (blank to finish): ").strip()
        if not file_path:
            break
        content = input("Enter file content (leave blank for empty file): ")
        append = input("Append if file exists? [y/N]: ").strip().lower() in ("y", "yes")
        result = create_or_modify_file(root / file_path, content, append)
        print(f"Created/modified file: {result}")


def parse_args():
    parser = argparse.ArgumentParser(description="Create project folders and optional files.")
    parser.add_argument(
        "--root",
        "-r",
        type=Path,
        default=Path.cwd(),
        help="Root directory for folder and file creation.",
    )
    parser.add_argument(
        "--no-folders",
        dest="create_folders",
        action="store_false",
        help="Skip default folder creation.",
    )
    parser.add_argument(
        "--folders",
        "-f",
        nargs="+",
        default=["scripts", "docs", "docker", "frontend", "backend"],
        help="List of folders to create.",
    )
    parser.add_argument(
        "--file",
        "-F",
        nargs="+",
        help="Relative file paths to create or modify.",
    )
    parser.add_argument(
        "--content",
        "-c",
        default="",
        help="Content to write into each created file.",
    )
    parser.add_argument(
        "--append",
        action="store_true",
        help="Append content to files instead of overwriting.",
    )
    parser.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Run in interactive mode.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    root = args.root

    if args.interactive:
        interactive_mode(root, args.folders)
        return

    if args.create_folders:
        for folder in create_directories(root, args.folders):
            print(f"Created folder: {folder}")

    if args.file:
        for file_path in args.file:
            path = root / file_path
            created = create_or_modify_file(path, args.content, args.append)
            print(f"Created/modified file: {created}")


if __name__ == "__main__":
    main()
