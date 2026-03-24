"""Punto de entrada de la aplicación de escritorio."""

from __future__ import annotations

from pathlib import Path

from servicios import load_election_context
from interfaz import AplicacionAnalizadorElectoral


def principal() -> None:
    """Ejecuta principal como parte del flujo principal del módulo."""
    repo_root = Path(__file__).resolve().parent.parent
    context = load_election_context(str(repo_root))
    app = AplicacionAnalizadorElectoral(context)
    app.mainloop()


if __name__ == "__main__":
    principal()
