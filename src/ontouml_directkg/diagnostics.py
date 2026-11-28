"""Production diagnostics and shared CLI/Python JSON export (DK-DIAG-04).

The report's required member names, types and context representations follow
the shared JSON contract. The CLI and explicit Python export use this writer.
Exact diagnostic identifiers outside DK-DIAG-04's stabilized eight-code v1 core
remain implementation-defined without a separate v1 catalogue; every produced
diagnostic must populate ``code`` as a nonempty string.
"""

from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
from typing import Literal

Outcome = Literal["completed", "completed-with-errors", "aborted"]
Severity = Literal["INFO", "WARNING", "ERROR"]


@dataclass(frozen=True)
class SourceLocation:
    """A diagnostic location identified by a JSON path or a relevant filesystem path."""

    path: str
    identifier: str | None = None
    element_type: str | None = None


@dataclass(frozen=True)
class Diagnostic:
    """One produced diagnostic, including its reason, effect and source context."""

    severity: Severity
    code: str
    message: str
    effect: str
    sources: tuple[SourceLocation, ...] = ()
    generated_iri: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.code, str) or not self.code:
            raise ValueError("Diagnostic code must be a nonempty string")


class DiagnosticsExportError(OSError):
    """Explicit report-delivery failure; the conversion result remains usable."""

    def __init__(self, destination: Path, cause: Exception):
        self.destination = destination
        self.cause = cause
        super().__init__(f"Cannot write diagnostics to {destination}: {cause}")


class _AbortConversion(Exception):
    """Internal control flow after a diagnostic establishes an accepted abort."""


class DiagnosticCollector:
    """Retain every produced event; presentation never filters this collection."""

    def __init__(self) -> None:
        self.events: list[Diagnostic] = []

    def add(self, severity: Severity, code: str, message: str, effect: str,
            sources: tuple[SourceLocation, ...] = (),
            generated_iri: str | None = None) -> None:
        self.events.append(Diagnostic(severity, code, message, effect, sources, generated_iri))


def export_report(outcome: Outcome, events: tuple[Diagnostic, ...],
                  destination: str | os.PathLike) -> Path:
    """Write the actual outcome/events without changing them or conversion state.

    This operation is separate from conversion. OSError failures are exposed as
    DiagnosticsExportError, retaining the destination and original failure.
    """
    for event in events:
        if not isinstance(event.code, str) or not event.code:
            raise ValueError("Diagnostic code must be a nonempty string")
    path = Path(destination)
    payload = {"outcome": outcome, "diagnostics": [asdict(event) for event in events]}
    data = (json.dumps(payload, ensure_ascii=True, indent=2) + "\n").encode("utf-8")
    try:
        path.write_bytes(data)
    except OSError as exc:
        raise DiagnosticsExportError(path, exc) from exc
    return path
