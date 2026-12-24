"""Gerador de style SFF1 (.sty) a partir de um preset.

SMF tipo 0, 4/4, marcadores SFF1/SInt + seções, canais de estilo 9-16
(bateria no 10, baixo no 11, acordes a partir do 12, metais 15/16 só
na Main B), partes melódicas em CMaj7, bloco CASM ao final.
"""
import io

import mido
from mido import Message, MetaMessage, MidiFile, MidiTrack

from .casm import BASS, BR1, BR2, DRUM, GTR, KEYS, PAD, PERC, casm_bytes

PPQ = 480
BAR = PPQ * 4
S16 = PPQ // 4


class _Builder:
    def __init__(self, preset, bpm):
        self.preset = preset
        self.bpm = bpm
        self.events = []
        self._order = 0

    def add(self, tick, msg):
        self.events.append((tick, self._order, msg))
        self._order += 1

    def note(self, tick, ch, pitch, vel, dur):
        self.add(tick, Message("note_on", channel=ch, note=pitch, velocity=vel))
        self.add(tick + dur, Message("note_off", channel=ch, note=pitch, velocity=0))

    def cc(self, tick, ch, control, value):
        self.add(tick, Message("control_change", channel=ch, control=control, value=value))

    def marker(self, tick, text):
        self.add(tick, MetaMessage("marker", text=text))

    # -- inicialização -----------------------------------------------------
    def init_bar(self):
        self.add(0, MetaMessage("track_name", name=self.preset.title))
        self.marker(0, "SFF1")
        self.marker(0, "SInt")
        self.add(0, MetaMessage("time_signature", numerator=4, denominator=4,
                                clocks_per_click=24, notated_32nd_notes_per_beat=8))
        self.add(0, MetaMessage("set_tempo", tempo=mido.bpm2tempo(self.bpm)))
        self.add(0, Message("sysex", data=(0x7E, 0x7F, 0x09, 0x01)))  # GM On
        voices = {  # canal: (bank_msb, bank_lsb, programa GM 0-idx, volume, pan)
            PERC: (127, 0, 0, 92, 64),    # kit padrão
            DRUM: (127, 0, 0, 108, 64),   # kit padrão
            BASS: (0, 0, 33, 110, 64),    # Fingered Bass
            KEYS: (0, 0, 0, 72, 50),      # Electric Piano
            GTR: (0, 0, 25, 84, 78),      # Nylon Guitar
            PAD: (0, 0, 48, 0, 64),       # silencioso
            BR1: (0, 0, 61, 86, 58),      # Brass Section
            BR2: (0, 0, 56, 78, 72),      # Trumpet
        }
        for ch, (msb, lsb, prog, vol, pan) in voices.items():
            self.cc(0, ch, 0, msb)
            self.cc(0, ch, 32, lsb)
            self.add(0, Message("program_change", channel=ch, program=prog))
            self.cc(0, ch, 7, vol)
            self.cc(0, ch, 10, pan)
            self.cc(0, ch, 91, 42)
            self.cc(0, ch, 93, 12)
            self.cc(0, ch, 11, 127)

    # -- padrões por compasso (originais, sobre CMaj7) ----------------------
    def drums(self, bar, level, fill=False, ending_hit=False):
        t0 = bar * BAR
        if ending_hit:
            for pitch, vel in [(36, 122), (49, 112), (38, 108)]:
                self.note(t0, DRUM, pitch, vel, PPQ * 3)
            self.note(t0, PERC, 54, 88, PPQ * 3)
            return
        if fill:
            for i in range(16):
                t = t0 + i * S16
                if i in (0, 6, 10):
                    self.note(t, DRUM, 36, 114, 100)
                if i < 8 and i % 2 == 0:
                    self.note(t, DRUM, 38, 68 + i * 5, 90)
                if i >= 8:
                    self.note(t, DRUM, [45, 47, 50, 47][(i - 8) % 4], 86 + (i - 8) * 4, 90)
                if i % 2 == 0:
                    self.note(t, PERC, 42, 66, 55)
            self.note(t0 + 14 * S16, PERC, 54, 96, 90)
            self.note(t0 + 15 * S16, DRUM, 49, 108, 110)
            return
        full = level >= 1
        for i in ([0, 6, 8, 14] if full else [0, 8, 10]):
            self.note(t0 + i * S16, DRUM, 36, 116, 110)
        for i in (4, 12):
            self.note(t0 + i * S16, DRUM, 38, 112, 110)
            self.note(t0 + i * S16, PERC, 39, 78, 90)
        for i in (range(16) if full else range(0, 16, 2)):
            self.note(t0 + i * S16, PERC, 42, 90 if i % 4 == 2 else 60, 55)
        if full:
            for i in (2, 7, 10, 15):
                self.note(t0 + i * S16, PERC, 54, 76, 70)
            for i, p in [(3, 63), (6, 64), (11, 63), (14, 64)]:
                self.note(t0 + i * S16, PERC, p, 70, 80)
            self.note(t0 + 15 * S16, PERC, 46, 64, 120)
        if level == 2:
            for i in (0, 4, 8, 12):
                self.note(t0 + i * S16, PERC, 56, 82, 90)

    def bass(self, bar, level, fill=False, ending_hit=False):
        t0 = bar * BAR
        if ending_hit:
            self.note(t0, BASS, 36, 116, PPQ * 3)
            return
        if fill:
            pat = [(0, 36, 240), (6, 43, 180), (10, 45, 140), (12, 43, 140), (14, 40, 140)]
        elif level >= 1:
            pat = [(0, 36, 220), (3, 36, 100), (6, 43, 180),
                   (8, 36, 220), (11, 40, 100), (14, 43, 180)]
        else:
            pat = [(0, 36, 300), (6, 43, 200), (8, 36, 300), (14, 43, 200)]
        for i, p, d in pat:
            self.note(t0 + i * S16, BASS, p, 108, d)

    def chords(self, bar, level, fill=False, ending_hit=False):
        t0 = bar * BAR
        cmaj7 = [60, 64, 67, 71]
        if ending_hit:
            for p in cmaj7:
                self.note(t0, KEYS, p, 94, PPQ * 3)
                self.note(t0, GTR, p - 12, 78, PPQ * 3)
            return
        if fill:
            for p in cmaj7:
                self.note(t0, KEYS, p, 88, PPQ)
                self.note(t0 + 8 * S16, KEYS, p, 88, PPQ)
            return
        for i in ([2, 6, 10, 14] if level >= 1 else [4, 12]):
            for p in cmaj7:
                self.note(t0 + i * S16, KEYS, p, 80, 180)
        for i in (range(16) if level >= 1 else range(0, 16, 2)):
            if level == 0 and i % 4 == 0:
                continue
            for p in [48, 52, 55, 59]:
                self.note(t0 + i * S16, GTR, p, 56 if i % 2 else 70, 70)

    def brass(self, abs_bar, idx):
        """Metais somente na Main B: respostas curtas originais sobre CMaj7."""
        riffs = [
            [(0, 72), (2, 71), (4, 67), (6, 64), (10, 67), (12, 72)],
            [(2, 67), (4, 71), (8, 72), (10, 76), (12, 72), (14, 71)],
            [(0, 76), (3, 72), (6, 71), (8, 67), (12, 71), (14, 72)],
            [(0, 72), (4, 67), (6, 64), (8, 67), (12, 72), (14, 79)],
        ]
        t0 = abs_bar * BAR
        for i, p in riffs[idx % 4]:
            self.note(t0 + i * S16, BR1, p, 84, 200)
            self.note(t0 + i * S16, BR2, p - 5, 70, 200)

    # -- montagem ------------------------------------------------------------
    def build(self):
        self.init_bar()
        bar = 1  # compasso 0 = inicialização
        for sec in self.preset.sections:
            self.marker(bar * BAR, sec.name)
            for b in range(sec.bars):
                cur = bar + b
                if sec.kind == "intro":
                    self.drums(cur, 0 if b < 2 else 2)
                    self.bass(cur, 0 if b < 3 else 1)
                    self.chords(cur, 0 if b < 2 else 1)
                elif sec.kind == "main_a":
                    self.drums(cur, 0); self.bass(cur, 0); self.chords(cur, 0)
                elif sec.kind == "main_b":
                    self.drums(cur, 1); self.bass(cur, 1); self.chords(cur, 1)
                    self.brass(cur, b)
                elif sec.kind == "fill":
                    self.drums(cur, 1, fill=True)
                    self.bass(cur, 1, fill=True)
                    self.chords(cur, 1, fill=True)
                elif sec.kind == "ending":
                    if b == 0:
                        self.drums(cur, 1); self.bass(cur, 1); self.chords(cur, 1)
                    else:
                        self.drums(cur, 0, ending_hit=True)
                        self.bass(cur, 0, ending_hit=True)
                        self.chords(cur, 0, ending_hit=True)
                else:
                    raise ValueError(f"tipo de seção desconhecido: {sec.kind}")
            bar += sec.bars
        self.add(bar * BAR, MetaMessage("end_of_track"))
        return bar


def generate(preset, bpm=None):
    """Retorna (sty_bytes, midi_bytes)."""
    bpm = bpm or preset.bpm
    b = _Builder(preset, bpm)
    b.build()
    mid = MidiFile(type=0, ticks_per_beat=PPQ)
    track = MidiTrack()
    mid.tracks.append(track)
    last = 0
    for tick, _, msg in sorted(b.events, key=lambda e: (e[0], e[1])):
        track.append(msg.copy(time=tick - last))
        last = tick
    buf = io.BytesIO()
    mid.save(file=buf)
    midi = buf.getvalue()
    sty = midi + casm_bytes([s.name for s in preset.sections])
    return sty, midi
