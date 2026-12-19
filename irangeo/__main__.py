"""Top-level CLI dispatcher: ``python3 -m irangeo <command> [args]``."""

from __future__ import annotations

import sys

from .registry import build as registry_build
from .scripts import build_evolution as evolution_cli
from .scripts import build_phase11 as phase11_cli
from .scripts import build_phase12 as phase12_cli
from .scripts import export_php as export_php_cli
from .scripts import ingest_census_1405 as census_1405_cli
from .scripts import ingest_lfs as lfs_cli
from .scripts import monitor as monitor_cli
from .scripts import rank as rank_cli
from .scripts import simulate_sis_v2 as sis_v2_cli
from .scripts import validate as validate_cli

COMMANDS = {
    "rank": rank_cli.main,
    "build-evolution": evolution_cli.main,
    "export-php": export_php_cli.main,
    "diff": export_php_cli.diff_main,
    "report": monitor_cli.main,
    "validate": validate_cli.main,
    "build-registry": registry_build.main,
    "ingest-census-1405": census_1405_cli.main,
    "ingest-lfs": lfs_cli.main,
    "build-phase11": phase11_cli.main,
    "build-phase12": phase12_cli.main,
    "simulate-sis-v2": sis_v2_cli.main,
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    if not args or args[0] in ("-h", "--help"):
        names = " | ".join(COMMANDS)
        print(f"Usage: python3 -m irangeo <{names}> [options]")
        return 0
    cmd = args[0]
    handler = COMMANDS.get(cmd)
    if handler is None:
        print(f"Unknown command {cmd!r}. Expected one of: {', '.join(COMMANDS)}", file=sys.stderr)
        return 2
    return handler(args[1:])


if __name__ == "__main__":
    raise SystemExit(main())
