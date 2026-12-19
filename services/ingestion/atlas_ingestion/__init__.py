"""Source adapters for the Dams Intelligence Atlas. Each module has pure parse functions and a fetch() -> Snapshot."""
from __future__ import annotations

from collections.abc import Callable


def _adapters() -> dict[str, Callable]:
    from . import cbp, eia, nid, openalex, qcew
    return {"nid": nid.fetch, "eia": eia.fetch, "qcew": qcew.fetch, "cbp": cbp.fetch, "openalex": openalex.fetch}


class _Lazy(dict):
    def _load(self) -> None:
        if not super().__len__():
            super().update(_adapters())

    def __getitem__(self, k):  # type: ignore[override]
        self._load()
        return super().__getitem__(k)

    def __contains__(self, k) -> bool:  # type: ignore[override]
        self._load()
        return super().__contains__(k)

    def __iter__(self):
        self._load()
        return super().__iter__()

    def __len__(self) -> int:
        self._load()
        return super().__len__()


ADAPTERS: dict[str, Callable] = _Lazy()
