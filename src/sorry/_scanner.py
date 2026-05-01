from __future__ import annotations

import ast
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable, Literal

MarkerKind = Literal["runtime", "decorator"]
Status = Literal["open", "expired", "invalid"]

_TARGETS = ("sorry", "unfinished")
_META_KEYS = ("issue", "owner", "expires", "basis")


@dataclass(frozen=True)
class Obligation:
    file: str
    line: int
    col: int
    marker_kind: MarkerKind
    target: str
    reason: str | None
    issue: str | None
    owner: str | None
    expires: str | None
    basis: str | None
    status: Status
    invalid_reason: str | None = None


class _ImportTable:
    """Tracks which local names refer to sorry.sorry / sorry.unfinished, plus module aliases."""

    def __init__(self) -> None:
        self.callable_aliases: dict[str, str] = {}
        self.module_aliases: set[str] = set()

    def add_from_import(self, name: str, asname: str | None) -> None:
        if name in _TARGETS:
            self.callable_aliases[asname or name] = name

    def add_module_import(self, name: str, asname: str | None) -> None:
        if name == "sorry":
            self.module_aliases.add(asname or name)

    def resolve_call(self, func: ast.expr) -> str | None:
        if isinstance(func, ast.Name):
            return self.callable_aliases.get(func.id)
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
            if func.value.id in self.module_aliases and func.attr in _TARGETS:
                return func.attr
        return None


def _literal_str(node: ast.expr) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _classify_expires(expires: str | None) -> tuple[Status, str | None]:
    if expires is None:
        return "open", None
    try:
        d = date.fromisoformat(expires)
    except ValueError:
        return "invalid", f"malformed expires {expires!r}"
    if date.today() > d:
        return "expired", None
    return "open", None


def _build_obligation(
    *,
    file: str,
    node: ast.Call,
    target: str,
    marker_kind: MarkerKind,
) -> Obligation:
    reason: str | None = None
    invalid_reason: str | None = None

    if not node.args:
        invalid_reason = "missing reason argument"
    else:
        first = node.args[0]
        reason = _literal_str(first)
        if reason is None:
            invalid_reason = "non-literal reason"

    if any(isinstance(a, ast.Starred) for a in node.args) or len(node.args) > 1:
        invalid_reason = invalid_reason or "unexpected positional args"

    meta: dict[str, str | None] = {k: None for k in _META_KEYS}
    for kw in node.keywords:
        if kw.arg is None:
            invalid_reason = invalid_reason or "**kwargs not allowed"
            continue
        if kw.arg not in _META_KEYS:
            invalid_reason = invalid_reason or f"unknown keyword {kw.arg!r}"
            continue
        # Allow None literal explicitly.
        if isinstance(kw.value, ast.Constant) and kw.value.value is None:
            meta[kw.arg] = None
            continue
        value = _literal_str(kw.value)
        if value is None:
            invalid_reason = invalid_reason or f"non-literal {kw.arg}"
            continue
        meta[kw.arg] = value

    if invalid_reason is not None:
        status: Status = "invalid"
    else:
        status, expires_problem = _classify_expires(meta["expires"])
        if expires_problem is not None:
            invalid_reason = expires_problem
            status = "invalid"

    return Obligation(
        file=file,
        line=node.lineno,
        col=node.col_offset,
        marker_kind=marker_kind,
        target=target,
        reason=reason,
        issue=meta["issue"],
        owner=meta["owner"],
        expires=meta["expires"],
        basis=meta["basis"],
        status=status,
        invalid_reason=invalid_reason,
    )


class _Visitor(ast.NodeVisitor):
    def __init__(self, file: str) -> None:
        self.file = file
        self.imports = _ImportTable()
        self.obligations: list[Obligation] = []

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self.imports.add_module_import(alias.name, alias.asname)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module == "sorry" and node.level == 0:
            for alias in node.names:
                self.imports.add_from_import(alias.name, alias.asname)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        target = self.imports.resolve_call(node.func)
        if target is not None:
            # Decorator calls are handled at FunctionDef so we don't double-record.
            if not getattr(node, "_sorry_is_decorator", False):
                self.obligations.append(
                    _build_obligation(
                        file=self.file,
                        node=node,
                        target=target,
                        marker_kind="runtime",
                    )
                )
        self.generic_visit(node)

    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        for deco in node.decorator_list:
            call = deco if isinstance(deco, ast.Call) else None
            func = call.func if call is not None else deco
            target = self.imports.resolve_call(func)
            if target is None:
                continue
            if call is None:
                # Bare @unfinished / @sorry — not the documented form, still record as invalid.
                synthetic = ast.Call(
                    func=func,
                    args=[],
                    keywords=[],
                    lineno=deco.lineno,
                    col_offset=deco.col_offset,
                )
                self.obligations.append(
                    _build_obligation(
                        file=self.file,
                        node=synthetic,
                        target=target,
                        marker_kind="decorator",
                    )
                )
                continue
            call._sorry_is_decorator = True  # type: ignore[attr-defined]
            self.obligations.append(
                _build_obligation(
                    file=self.file,
                    node=call,
                    target=target,
                    marker_kind="decorator",
                )
            )
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_function(node)


def scan_source(source: str, file: str = "<string>") -> list[Obligation]:
    tree = ast.parse(source, filename=file)
    visitor = _Visitor(file)
    visitor.visit(tree)
    return visitor.obligations


def scan_file(path: Path) -> list[Obligation]:
    source = path.read_text(encoding="utf-8")
    return scan_source(source, file=str(path))


def iter_python_files(paths: Iterable[Path]) -> Iterable[Path]:
    for p in paths:
        if p.is_file() and p.suffix == ".py":
            yield p
        elif p.is_dir():
            for child in sorted(p.rglob("*.py")):
                yield child


def scan_paths(paths: Iterable[Path]) -> list[Obligation]:
    out: list[Obligation] = []
    for f in iter_python_files(paths):
        out.extend(scan_file(f))
    return out
