"""Pure route helpers shared by source inventory and deployment verification."""
from pathlib import Path


def route_output_path(route: str) -> str:
    if route.endswith("/"):
        return route.lstrip("/") + "index.html"
    return route.lstrip("/")


def route_for_html(path: Path, root: Path) -> str:
    relative = path.relative_to(root)
    if relative.name == "index.html":
        parent = relative.parent.as_posix()
        return "/" if parent == "." else f"/{parent}/"
    return "/" + relative.as_posix()


def html_routes(root: Path) -> set[str]:
    if not root.is_dir():
        return set()
    return {route_for_html(path, root) for path in root.rglob("*.html") if path.is_file()}
