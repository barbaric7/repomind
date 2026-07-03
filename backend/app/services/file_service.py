from pathlib import Path

HIDDEN_DIRECTORIES = {
    ".git", "__pycache__", "node_modules", ".venv", "venv",
    ".mypy_cache", ".pytest_cache", ".tox",
}


def build_tree(directory: Path):
    tree = []

    for item in sorted(
        directory.iterdir(),
        key=lambda p: (p.is_file(), p.name.lower()),
    ):

        if item.is_dir() and item.name in HIDDEN_DIRECTORIES:
            continue

        node = {
            "name": item.name,
            "type": "directory" if item.is_dir() else "file",
        }

        if item.is_dir():
            node["children"] = build_tree(item)

        tree.append(node)

    return tree
