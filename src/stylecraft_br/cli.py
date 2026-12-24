"""CLI: generate | validate | inspect | list-presets."""
import argparse
import sys
from pathlib import Path

from .inspect import inspect_text, validate
from .presets import PRESETS
from .style import generate


def main(argv=None):
    p = argparse.ArgumentParser(prog="stylecraft-br",
                                description="Cria ritmos .sty (SFF1) originais "
                                            "para Yamaha PSR-E483 e similares.")
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="gera .sty a partir de um preset")
    g.add_argument("--preset", default="arrocha", choices=sorted(PRESETS))
    g.add_argument("--bpm", type=int, default=None, help="andamento (padrão: do preset)")
    g.add_argument("-o", "--output", default=None, help="arquivo .sty de saída")
    g.add_argument("--mid", action="store_true", help="também grava prévia .mid")

    v = sub.add_parser("validate", help="valida marcadores, seções e CASM")
    v.add_argument("file")

    i = sub.add_parser("inspect", help="mostra seções, canais e notas")
    i.add_argument("file")

    sub.add_parser("list-presets", help="lista os presets disponíveis")

    args = p.parse_args(argv)

    if args.cmd == "list-presets":
        for preset in PRESETS.values():
            print(f"{preset.name}: {preset.title}, {preset.bpm} BPM — {preset.description}")
        return 0

    if args.cmd == "generate":
        preset = PRESETS[args.preset]
        sty, midi = generate(preset, bpm=args.bpm)
        out = Path(args.output or f"{preset.name}.sty")
        out.write_bytes(sty)
        print(f"{out} ({len(sty)} bytes) — {preset.title}, {args.bpm or preset.bpm} BPM")
        if args.mid:
            mid_path = out.with_suffix(".mid")
            mid_path.write_bytes(midi)
            print(f"{mid_path} ({len(midi)} bytes) — prévia MIDI")
        ok, problems, _ = validate(sty)
        print("Validação:", "ok" if ok else "; ".join(problems))
        return 0 if ok else 1

    data = Path(args.file).read_bytes()
    if args.cmd == "validate":
        ok, problems, info = validate(data)
        if ok:
            print(f"{args.file}: válido — {len(info['sections'])} seções, "
                  f"CASM com {info['casm']['ctabs']} Ctab")
            return 0
        print(f"{args.file}: INVÁLIDO")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    if args.cmd == "inspect":
        print(inspect_text(data))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
