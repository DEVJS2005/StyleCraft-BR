"""Validação e inspeção de arquivos .sty (SFF1)."""
import io
from collections import Counter, defaultdict

import mido

from .casm import parse_casm
from .style import BAR, PPQ

KNOWN_SECTIONS = {
    "Intro A", "Intro B", "Intro C", "Intro D",
    "Main A", "Main B", "Main C", "Main D",
    "Fill In AA", "Fill In AB", "Fill In BA", "Fill In BB",
    "Fill In CC", "Fill In DD", "Ending A", "Ending B", "Ending C", "Ending D",
}


def _parse(data):
    casm = None
    casm_error = None
    try:
        casm = parse_casm(data)
        midi_data = data[:casm["offset"]]
    except ValueError as exc:
        casm_error = str(exc)
        midi_data = data
    mid = mido.MidiFile(file=io.BytesIO(midi_data))
    markers, notes, programs, tempo = [], Counter(), {}, None
    notes_by_section = defaultdict(Counter)
    tick = 0
    current = None
    for msg in mid.tracks[0]:
        tick += msg.time
        if msg.type == "marker":
            markers.append((tick, msg.text))
            if msg.text in KNOWN_SECTIONS:
                current = msg.text
        elif msg.type == "set_tempo":
            tempo = round(mido.tempo2bpm(msg.tempo))
        elif msg.type == "program_change":
            programs[msg.channel + 1] = msg.program
        elif msg.type == "note_on" and msg.velocity > 0:
            notes[msg.channel + 1] += 1
            if current:
                notes_by_section[current][msg.channel + 1] += 1
    sections = []
    sec_markers = [(t, n) for t, n in markers if n in KNOWN_SECTIONS]
    for i, (t, name) in enumerate(sec_markers):
        end = sec_markers[i + 1][0] if i + 1 < len(sec_markers) else tick
        sections.append({"name": name, "start_bar": t // BAR,
                         "bars": (end - t) // BAR})
    return {
        "midi_type": mid.type, "ppq": mid.ticks_per_beat, "bpm": tempo,
        "markers": [n for _, n in markers], "sections": sections,
        "notes_by_channel": dict(sorted(notes.items())),
        "programs": dict(sorted(programs.items())),
        "notes_by_section": {k: dict(sorted(v.items()))
                             for k, v in notes_by_section.items()},
        "casm": casm, "casm_error": casm_error, "total_bars": tick // BAR,
    }


def validate(data):
    """Retorna (ok, lista_de_problemas, info)."""
    problems = []
    if not data.startswith(b"MThd"):
        return False, ["arquivo não começa com MThd (não é SMF)"], {}
    try:
        info = _parse(data)
    except Exception as exc:  # MIDI ilegível
        return False, [f"MIDI ilegível: {exc}"], {}
    if info["midi_type"] != 0:
        problems.append(f"MIDI tipo {info['midi_type']}, esperado 0")
    for required in ("SFF1", "SInt"):
        if required not in info["markers"]:
            problems.append(f"marcador {required} ausente")
    if not info["sections"]:
        problems.append("nenhuma seção (Main/Fill/Intro/Ending) encontrada")
    for sec in info["sections"]:
        if sec["bars"] < 1:
            problems.append(f"seção {sec['name']} com {sec['bars']} compassos")
    bad = [c for c in info["notes_by_channel"] if not 9 <= c <= 16]
    if bad:
        problems.append(f"notas fora dos canais de estilo 9-16: {bad}")
    if info["casm_error"]:
        problems.append(info["casm_error"])
    elif info["casm"]["ctabs"] < 1:
        problems.append("CASM sem nenhum Ctab")
    return not problems, problems, info


def inspect_text(data):
    ok, problems, info = validate(data)
    lines = [f"Válido: {'sim' if ok else 'NÃO'}"]
    if problems:
        lines += [f"  problema: {p}" for p in problems]
    if info:
        lines.append(f"MIDI tipo {info['midi_type']} | PPQ {info['ppq']} | "
                     f"{info['bpm']} BPM | {info['total_bars']} compassos")
        lines.append("Seções:")
        for s in info["sections"]:
            lines.append(f"  {s['name']}: {s['bars']} compasso(s) "
                         f"(começa no {s['start_bar']})")
        lines.append("Notas por canal (1-indexado):")
        for ch, n in info["notes_by_channel"].items():
            lines.append(f"  canal {ch}: {n} notas, programa {info['programs'].get(ch)}")
        if info["casm"]:
            c = info["casm"]
            lines.append(f"CASM: {c['size']} bytes, {c['ctabs']} Ctab, "
                         f"seções {', '.join(c['sections'])}")
    return "\n".join(lines)
