"""Command modules. Each module in this package that defines `register(sub)` adds its own parsers to the library command line;
a parser sets `fn` to the function that runs it (`fn(args) -> exit code`). The scenario and trigger commands live here."""
from __future__ import annotations

import importlib
import pkgutil


def register_all(sub) -> None:
    for info in sorted(pkgutil.iter_modules(__path__), key=lambda i: i.name):
        module = importlib.import_module(f"{__name__}.{info.name}")
        register = getattr(module, "register", None)
        if register is None:
            continue
        try:
            register(sub)
        except Exception as exc:
            raise SystemError(f"command module {info.name} could not register: {exc}") from exc
