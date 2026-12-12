
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

PAGES = ROOT / "app" / "pages"
VIEWMODELS = ROOT / "app" / "viewmodels"
REPOSITORIES = ROOT / "app" / "repositories"

# Exception imports allowed in presentation code.
ALLOWED_PAGE_DB_IMPORTS = {
    "LoginLockedError",
}

ALLOWED_VIEWMODEL_DB_IMPORTS = {
    "require_user_permission",
}

results = {"PASS": [], "FAIL": [], "WARNING": []}


def report(status, message):
    results[status].append(message)


def python_files(folder):
    if not folder.exists():
        return []
    return sorted(
        path for path in folder.rglob("*.py")
        if "__pycache__" not in path.parts
    )


def read_ast(path):
    try:
        source = path.read_text(encoding="utf-8-sig")
        return ast.parse(source)
    except (OSError, SyntaxError, UnicodeError) as error:
        report("FAIL", f"{path.relative_to(ROOT)}: cannot parse ({error})")
        return None


def imported_modules(tree):
    imports = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append((alias.name, None))

        elif isinstance(node, ast.ImportFrom):
            names = {alias.name for alias in node.names}
            imports.append((node.module or "", names))

    return imports


def is_database_module(module):
    return (
        module == "database"
        or module == "app.db"
        or module.startswith("database.")
        or module.startswith("app.db.")
    )


def database_calls(tree):
    found = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue

        func = node.func

        if isinstance(func, ast.Attribute):
            method = func.attr
            owner = func.value

            if (
                method == "connect"
                and isinstance(owner, ast.Name)
                and owner.id == "sqlite3"
            ):
                found.append("sqlite3.connect()")

            elif (
                method in {"execute", "executemany", "cursor",
                           "commit", "rollback"}
                and isinstance(owner, ast.Name)
                and owner.id.lower() in {
                    "conn", "connection", "cursor", "db", "database"
                }
            ):
                found.append(f"{owner.id}.{method}()")

        elif isinstance(func, ast.Name):
            if func.id in {"get_connection"}:
                found.append(f"{func.id}()")

    return found


def check_pages():
    files = python_files(PAGES)

    if not files:
        report("FAIL", "Pages directory is missing or empty.")
        return

    violations = []

    for path in files:
        tree = read_ast(path)
        if tree is None:
            continue

        for module, names in imported_modules(tree):
            if is_database_module(module):
                imported_names = names or set()

                if not imported_names or not imported_names.issubset(
                    ALLOWED_PAGE_DB_IMPORTS
                ):
                    violations.append(
                        f"{path.relative_to(ROOT)} imports {module}"
                    )

        for call in database_calls(tree):
            violations.append(
                f"{path.relative_to(ROOT)} uses {call}"
            )

    if violations:
        for item in violations:
            report("FAIL", f"Page database access: {item}")
    else:
        report(
            "PASS",
            f"Pages: {len(files)} files checked; no direct database access found."
        )


def check_viewmodels():
    files = python_files(VIEWMODELS)

    if not files:
        report("FAIL", "ViewModels directory is missing or empty.")
        return

    missing_repository = []
    direct_access = []

    for path in files:
        if path.name == "__init__.py":
            continue

        tree = read_ast(path)
        if tree is None:
            continue

        imports = imported_modules(tree)

        uses_repository = any(
            module == "app.repositories"
            or module.startswith("app.repositories.")
            for module, _ in imports
        )

        if not uses_repository:
            missing_repository.append(path.name)

        for module, names in imports:
            if is_database_module(module):
                imported_names = names or set()

                if not imported_names or not imported_names.issubset(
                    ALLOWED_VIEWMODEL_DB_IMPORTS
                ):
                    direct_access.append(
                        f"{path.name} imports {module}"
                    )

        for call in database_calls(tree):
            direct_access.append(f"{path.name} uses {call}")

    if missing_repository:
        for name in missing_repository:
            report(
                "WARNING",
                f"ViewModel does not import a repository: {name}"
            )
    else:
        report(
            "PASS",
            f"ViewModels: {len(files) - 1} modules delegate through repositories."
        )

    if direct_access:
        for item in direct_access:
            report("FAIL", f"ViewModel database bypass: {item}")
    else:
        report("PASS", "No direct database operations found in ViewModels.")


def check_repositories():
    files = [
        path for path in python_files(REPOSITORIES)
        if path.name != "__init__.py"
    ]

    if not files:
        report("FAIL", "Repositories directory is missing or empty.")
        return

    missing_access = []

    for path in files:
        tree = read_ast(path)
        if tree is None:
            continue

        imports = imported_modules(tree)

        uses_database = any(
            is_database_module(module)
            for module, _ in imports
        )

        has_database_calls = bool(database_calls(tree))

        if not uses_database and not has_database_calls:
            missing_access.append(path.name)

    if missing_access:
        for name in missing_access:
            report(
                "WARNING",
                f"Repository has no recognizable database delegation: {name}"
            )
    else:
        report(
            "PASS",
            f"Repositories: {len(files)} modules contain database access/delegation."
        )


def check_shared_structure():
    required = [
        ROOT / "main.py",
        PAGES,
        VIEWMODELS,
        REPOSITORIES,
    ]

    missing = [str(path.relative_to(ROOT)) for path in required
               if not path.exists()]

    if missing:
        for item in missing:
            report("FAIL", f"Missing shared component: {item}")
    else:
        report(
            "PASS",
            "Shared app structure and main.py entry point exist."
        )

    if (ROOT / "main.py").is_file():
        tree = read_ast(ROOT / "main.py")

        if tree:
            uses_pages = any(
                module == "app.pages"
                or module.startswith("app.pages.")
                for module, _ in imported_modules(tree)
            )

            if uses_pages:
                report(
                    "PASS",
                    "main.py imports the shared app.pages package."
                )
            else:
                report(
                    "WARNING",
                    "Could not verify shared Pages imports in main.py."
                )

    report(
        "WARNING",
        "Static check only: actual Web and Android runtime parity "
        "must be verified separately."
    )


def main():
    print("\nKAWATCAMSUR ARCHITECTURE LAYER CHECK")
    print("=" * 45)

    check_pages()
    check_viewmodels()
    check_repositories()
    check_shared_structure()

    for status in ("PASS", "WARNING", "FAIL"):
        print(f"\n{status} ({len(results[status])})")

        for message in results[status]:
            print(f"  - {message}")

    print("\n" + "=" * 45)

    if results["FAIL"]:
        print("RESULT: FAILED - Architecture violations detected.")
        return 1

    print("RESULT: PASSED - No detected architecture violations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
