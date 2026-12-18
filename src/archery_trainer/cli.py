"""Minimal, stdlib-only command line interface for the archery trainer MVP.

The CLI deliberately links only the parts of the project that are available
without third-party packages:

* CONTEXT.md part 2 (capture / manual shot markers) is represented by a
  placeholder ``analyze`` command. Full analysis requires ``cv2`` and
  ``mediapipe`` plus manual shot marking, so it is left as a TODO here.
* CONTEXT.md part 7 (Verlauf / per-shot history) is exposed through the
  ``shots list`` and ``shots summarize`` commands, backed by
  :class:`~archery_trainer.history.ShotHistory`.

No OpenCV, MediaPipe or NumPy import happens at module level: importing and
running this CLI works in a plain Python environment.
"""

from __future__ import annotations

import argparse
import json

from .history import ShotHistory

#: History location used when ``--history`` is not supplied.
DEFAULT_HISTORY = "history.json"


def _add_history_argument(
    parser: argparse.ArgumentParser, *, suppress_default: bool = False
) -> None:
    """Add the shared ``--history`` option to an argument parser.

    Args:
        parser: The parser to attach the option to.
        suppress_default: When ``True``, do not write a default value into the
            namespace. This lets a leaf subcommand accept ``--history`` after
            the command name without overwriting a value already parsed at the
            ``shots`` group level.
    """
    parser.add_argument(
        "--history",
        default=argparse.SUPPRESS if suppress_default else DEFAULT_HISTORY,
        help=(
            "Path to the shot-history JSON file "
            f"(default: {DEFAULT_HISTORY!r})."
        ),
    )


def _build_parser() -> argparse.ArgumentParser:
    """Build the argparse tree for the CLI.

    Returns:
        A configured :class:`argparse.ArgumentParser` with ``shots list``,
        ``shots summarize`` and ``analyze`` subcommands.
    """
    parser = argparse.ArgumentParser(
        prog="archery-trainer",
        description="Local, stdlib-only CLI for archery shot history (MVP).",
    )
    subparsers = parser.add_subparsers(dest="command")

    # --- shots -------------------------------------------------------------
    shots = subparsers.add_parser(
        "shots", help="Inspect the local shot history (CONTEXT.md part 7)."
    )
    _add_history_argument(shots)
    shots_sub = shots.add_subparsers(dest="shots_command")

    list_parser = shots_sub.add_parser(
        "list", help="Print all stored shots as JSON."
    )
    _add_history_argument(list_parser, suppress_default=True)

    summarize_parser = shots_sub.add_parser(
        "summarize", help="Print anchor_spread() as JSON."
    )
    _add_history_argument(summarize_parser, suppress_default=True)

    # --- analyze (stub) -----------------------------------------------------
    analyze = subparsers.add_parser(
        "analyze",
        help="Analyze a shot (not implemented in the stdlib-only MVP).",
    )
    analyze.add_argument(
        "--video",
        default=None,
        help="Optional local recording; reserved for a future implementation.",
    )

    return parser


def _run_shots(args: argparse.Namespace) -> int:
    """Execute a ``shots`` subcommand.

    Args:
        args: Parsed namespace carrying ``shots_command`` and ``history``.

    Returns:
        ``0`` on success, ``1`` for an unknown ``shots`` subcommand.
    """
    history_path = getattr(args, "history", None) or DEFAULT_HISTORY
    history = ShotHistory(history_path)

    command = getattr(args, "shots_command", None)
    if command == "list":
        print(json.dumps(history.list_shots(), ensure_ascii=False))
        return 0
    if command == "summarize":
        print(json.dumps(history.anchor_spread(), ensure_ascii=False))
        return 0
    return 1


def main(argv: list[str] | None = None) -> int:
    """Run the CLI.

    Args:
        argv: Argument vector without the program name. When ``None``,
            arguments are read from ``sys.argv`` by argparse.

    Returns:
        A process exit code: ``0`` for handled commands (including the
        ``analyze`` placeholder) and ``1`` for an unhandled ``shots``
        subcommand.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)

    command = getattr(args, "command", None)
    if command == "shots":
        return _run_shots(args)
    if command == "analyze":
        print(
            "analyze is not implemented in this MVP: it requires cv2/mediapipe "
            "and manual shot marking (TODO)."
        )
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":  # pragma: no cover - manual entry point
    raise SystemExit(main())
