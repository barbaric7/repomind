from pathlib import Path


def build_tree(directory: Path):
    tree = []

    for item in sorted(directory.iterdir()):

        node = {
            "name": item.name,
            "type": "directory" if item.is_dir() else "file",
        }

        if item.is_dir():
            node["children"] = build_tree(item)

        tree.append(node)

    return tree