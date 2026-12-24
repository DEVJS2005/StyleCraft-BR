import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from stylecraft_br.cli import main
from stylecraft_br.inspect import validate
from stylecraft_br.presets import PRESETS
from stylecraft_br.style import generate


def test_arrocha_gera_e_valida():
    sty, midi = generate(PRESETS["arrocha"])
    ok, problems, info = validate(sty)
    assert ok, problems
    assert info["bpm"] == 140
    assert info["midi_type"] == 0
    assert "SFF1" in info["markers"] and "SInt" in info["markers"]
    assert info["casm"]["ctabs"] == 8
    assert midi.startswith(b"MThd") and b"CASM" not in midi


def test_secoes_e_compassos():
    sty, _ = generate(PRESETS["arrocha"])
    _, _, info = validate(sty)
    got = {s["name"]: s["bars"] for s in info["sections"]}
    assert got == {"Main A": 4, "Fill In AA": 1, "Intro A": 4,
                   "Ending A": 2, "Main B": 4, "Fill In BB": 1}


def test_canais_e_metais_so_na_main_b():
    sty, _ = generate(PRESETS["arrocha"])
    _, _, info = validate(sty)
    assert set(info["notes_by_channel"]) <= set(range(9, 17))
    assert 10 in info["notes_by_channel"]  # bateria
    assert 11 in info["notes_by_channel"]  # baixo
    for name, chans in info["notes_by_section"].items():
        if name != "Main B":
            assert 15 not in chans and 16 not in chans, name
    assert 15 in info["notes_by_section"]["Main B"]


def test_bpm_customizado():
    sty, _ = generate(PRESETS["arrocha"], bpm=120)
    _, _, info = validate(sty)
    assert info["bpm"] == 120


def test_validate_rejeita_lixo():
    ok, problems, _ = validate(b"nao e um style")
    assert not ok and problems


def test_validate_rejeita_sem_casm():
    _, midi = generate(PRESETS["arrocha"])
    ok, problems, _ = validate(midi)  # MIDI puro, sem CASM
    assert not ok
    assert any("CASM" in p for p in problems)


def test_cli_generate_validate_inspect(tmp_path, capsys):
    out = tmp_path / "arrocha.sty"
    assert main(["generate", "--preset", "arrocha", "-o", str(out), "--mid"]) == 0
    assert out.exists() and out.with_suffix(".mid").exists()
    assert main(["validate", str(out)]) == 0
    assert main(["inspect", str(out)]) == 0
    assert "Main B" in capsys.readouterr().out
    assert main(["list-presets"]) == 0
