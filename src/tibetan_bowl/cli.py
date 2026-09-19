"""Command-line interface: render a singing bowl strike to a WAV file.

Designed to be driven by scripts and agents:
  * every parameter has a flag and a sane default
  * ``--json`` emits a machine-readable mode table
  * failures print a one-line message to stderr and exit nonzero
"""

import argparse
import json
import sys

from . import __version__
from .core import (
    DURATION_S,
    MATERIAL_ALIASES,
    MATERIALS,
    Q_DEFAULT,
    SAMPLE_RATE,
    audio_to_wav_bytes,
    resolve_material,
    synthesize_bowl,
)

PROG = "tibetan-bowl"


def _positive(name, minimum=0.0, maximum=None):
    """Build an argparse type that rejects out-of-range values."""

    def parse(text):
        try:
            value = float(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"{name} must be a number, got {text!r}")
        if not value > minimum:
            raise argparse.ArgumentTypeError(f"{name} must be greater than {minimum}")
        if maximum is not None and value > maximum:
            raise argparse.ArgumentTypeError(f"{name} must be at most {maximum}")
        return value

    return parse


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog=PROG,
        description="Synthesize a Tibetan singing bowl strike and write a 16-bit mono WAV.",
        epilog="Example: %(prog)s -R 15 -a 3.5 --material crystal -Q 6000 -o bowl.wav",
    )
    p.add_argument("--version", action="version", version=f"{PROG} {__version__}")
    p.add_argument(
        "--list-materials", action="store_true",
        help="print the available materials and exit",
    )
    p.add_argument(
        "-o", "--output", default="bowl.wav", metavar="PATH",
        help="output WAV path, or '-' for stdout (default: %(default)s)",
    )
    p.add_argument(
        "-R", "--radius", type=_positive("radius", 0.0), default=12.0, metavar="CM",
        help="bowl radius in cm (default: %(default)s)",
    )
    p.add_argument(
        "-a", "--thickness", type=_positive("thickness", 0.0), default=3.0, metavar="MM",
        help="wall thickness in mm (default: %(default)s)",
    )
    p.add_argument(
        "-H", "--height", type=_positive("height", 0.0), default=10.0, metavar="CM",
        help="bowl height in cm (default: %(default)s)",
    )
    p.add_argument(
        "-m", "--material", default="bronze", metavar="NAME",
        help="material name or alias; see --list-materials (default: %(default)s)",
    )
    p.add_argument(
        "-s", "--strength", type=_positive("strength", 0.0, 1.0), default=0.8,
        metavar="0-1", help="strike strength, 0-1 (default: %(default)s)",
    )
    p.add_argument(
        "-Q", "--quality", type=_positive("Q", 0.0), default=Q_DEFAULT, metavar="Q",
        help="quality factor; tau = Q/(pi*f) (default: %(default)s)",
    )
    p.add_argument(
        "-d", "--duration", type=_positive("duration", 0.0), default=DURATION_S,
        metavar="SECONDS", help="recording length in seconds (default: %(default)s)",
    )
    p.add_argument(
        "--json", action="store_true",
        help="emit the mode table as JSON instead of a human-readable summary",
    )
    p.add_argument(
        "-q", "--quiet", action="store_true", help="suppress the summary output",
    )
    return p


def _list_materials(stream) -> None:
    alias_of = {}
    for alias, canonical in MATERIAL_ALIASES.items():
        alias_of.setdefault(canonical, []).append(alias)
    for canonical, props in MATERIALS.items():
        aliases = ", ".join(sorted(alias_of.get(canonical, [])))
        print(
            f"{canonical}\n"
            f"    aliases: {aliases or '(none)'}\n"
            f"    E={props['E']/1e9:g} GPa  rho={props['rho']:g} kg/m^3  nu={props['nu']:g}",
            file=stream,
        )


def _summary(args, modes, path_label, nbytes) -> dict:
    return {
        "output": path_label,
        "bytes": nbytes,
        "sample_rate": SAMPLE_RATE,
        "duration_s": args.duration,
        "radius_cm": args.radius,
        "thickness_mm": args.thickness,
        "height_cm": args.height,
        "material": resolve_material(args.material),
        "strength": args.strength,
        "Q": args.quality,
        "modes": [
            {
                "m": e["m"],
                "n": e["n"],
                "lambda": e["lam"],
                "freq_hz": round(float(e["freq_hz"]), 4),
                "amplitude": round(float(e["amplitude"]), 6),
                "tau_s": round(float(e["tau"]), 4),
            }
            for e in modes
        ],
    }


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list_materials:
        _list_materials(sys.stdout)
        return 0

    to_stdout = args.output == "-"
    # Keep stdout clean for the WAV stream when piping.
    report = sys.stderr if to_stdout else sys.stdout

    try:
        material = resolve_material(args.material)
        audio, modes = synthesize_bowl(
            args.radius,
            args.thickness,
            args.height,
            material,
            args.strength,
            Q=args.quality,
            duration_s=args.duration,
        )
    except ValueError as exc:
        print(f"{PROG}: error: {exc}", file=sys.stderr)
        return 1

    wav_bytes = audio_to_wav_bytes(audio)

    try:
        if to_stdout:
            sys.stdout.buffer.write(wav_bytes)
            sys.stdout.buffer.flush()
            path_label = "-"
        else:
            with open(args.output, "wb") as fh:
                fh.write(wav_bytes)
            path_label = args.output
    except OSError as exc:
        print(f"{PROG}: error: cannot write {args.output}: {exc}", file=sys.stderr)
        return 1

    if args.quiet:
        return 0

    summary = _summary(args, modes, path_label, len(wav_bytes))
    if args.json:
        print(json.dumps(summary, indent=2), file=report)
    else:
        print(
            f"Saved: {path_label}  ({len(wav_bytes)/1024:.1f} KB, "
            f"{args.duration:g}s @ {SAMPLE_RATE} Hz)",
            file=report,
        )
        print(f"Material: {summary['material']}", file=report)
        print(f"{'Mode':<8}{'Freq (Hz)':>12}{'Amp':>10}{'Tau (s)':>10}", file=report)
        for e in summary["modes"]:
            print(
                f"({e['m']},{e['n']}){'':<3}{e['freq_hz']:>12.1f}"
                f"{e['amplitude']:>10.3f}{e['tau_s']:>10.2f}",
                file=report,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
