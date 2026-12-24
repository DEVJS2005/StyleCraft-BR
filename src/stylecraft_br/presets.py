"""Presets de ritmos brasileiros originais.

Cada preset é um padrão original (sem melodia copiada de artista),
escrito sobre o acorde-fonte CMaj7 para o teclado transpor.
Novos presets (forró, piseiro...) entram aqui seguindo o mesmo desenho.
"""
from dataclasses import dataclass, field


@dataclass
class Section:
    name: str          # nome exato do marcador Yamaha
    bars: int
    kind: str          # intro | main_a | main_b | fill | ending


@dataclass
class Preset:
    name: str
    title: str
    bpm: int
    description: str
    sections: list = field(default_factory=list)


# Ordem no arquivo segue a convenção Yamaha (grupo A, depois grupo B).
ARROCHA = Preset(
    name="arrocha",
    title="Arrocha dançante",
    bpm=140,
    description="Arrocha dançante original: Main A leve (verso), Main B cheia "
                "com metais (refrão), viradas AA/BB, intro e ending.",
    sections=[
        Section("Main A", 4, "main_a"),
        Section("Fill In AA", 1, "fill"),
        Section("Intro A", 4, "intro"),
        Section("Ending A", 2, "ending"),
        Section("Main B", 4, "main_b"),
        Section("Fill In BB", 1, "fill"),
    ],
)

PRESETS = {ARROCHA.name: ARROCHA}
