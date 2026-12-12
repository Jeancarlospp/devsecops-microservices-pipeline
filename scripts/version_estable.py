#!/usr/bin/env python3
"""Calcula la siguiente versión estable a partir de las etiquetas existentes (sección 5.6, paso 6).

Lee las etiquetas por la entrada estándar (``git tag --list 'v*'``), una por línea, e imprime la siguiente: la
primera versión estable es v1.0.0 y cada integración posterior en main sube el número de parche. Las etiquetas que
no siguen el formato vMAYOR.MENOR.PARCHE se ignoran.
"""

from __future__ import annotations

import re
import sys
from collections.abc import Iterable

FORMATO = re.compile(r"v(\d+)\.(\d+)\.(\d+)")
PRIMERA_VERSION = "v1.0.0"


def siguiente_version(etiquetas: Iterable[str]) -> str:
    versiones = [tuple(map(int, m.groups())) for e in etiquetas if (m := FORMATO.fullmatch(e.strip()))]
    if not versiones:
        return PRIMERA_VERSION
    mayor, menor, parche = max(versiones)
    return f"v{mayor}.{menor}.{parche + 1}"


def main() -> int:
    print(siguiente_version(sys.stdin))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
