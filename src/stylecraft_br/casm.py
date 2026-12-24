"""Bloco CASM (SFF1): CSEG/Sdec/Ctab.

O CASM é formato proprietário Yamaha, sem especificação oficial pública
completa. A estrutura aqui segue a documentação comunitária (PSR Tutorial /
Jørgen Sørensen) e só o teste no teclado confirma a aceitação.
"""
import struct

# Canais 0-indexados (some 1 para o número no teclado)
PERC, DRUM, BASS, KEYS, GTR, PAD, BR1, BR2 = 8, 9, 10, 11, 12, 13, 14, 15


def _ctab(src, name, ntr, ntt, high_key, lo, hi, rtr, drum=False):
    # Formato Ctab SFF1 (27 bytes): canal fonte, nome 8, canal destino,
    # editavel, note mute (0F FF = todas tocam), chord mute
    # (07 FF FF FF FF = todos acordes tocam), raiz C, tipo Maj7,
    # NTR, NTT, high key, limites, RTR, marcador final.
    d = bytes([src]) + name.encode().ljust(8, b" ")[:8] + bytes([src, 0])
    d += bytes([0x0F, 0xFF])
    d += bytes([0x07, 0xFF, 0xFF, 0xFF, 0xFF])
    d += bytes([0, 2, ntr, ntt, high_key, lo, hi, rtr, 0])
    assert len(d) == 27, len(d)
    return b"Ctab" + struct.pack(">I", len(d)) + d


def casm_bytes(section_names):
    """CASM com um Ctab por canal de estilo (9-16), fonte CMaj7.

    Bateria/percussão: sem transposição. Baixo: NTT bass.
    Acordes: NTT chord root-fixed. Metais/frase: NTT melody.
    """
    ctabs = b"".join([
        _ctab(PERC, "Rhythm1", 0, 0x00, 11, 0, 127, 0, drum=True),
        _ctab(DRUM, "Rhythm2", 0, 0x00, 11, 0, 127, 0, drum=True),
        _ctab(BASS, "Bass",    0, 3, 7, 28, 55, 3),
        _ctab(KEYS, "Chord1",  1, 2, 11, 48, 84, 3),
        _ctab(GTR,  "Chord2",  1, 2, 11, 36, 72, 3),
        _ctab(PAD,  "Pad",     1, 2, 11, 48, 96, 1),
        _ctab(BR1,  "Phrase1", 0, 1, 7, 55, 96, 3),
        _ctab(BR2,  "Phrase2", 0, 1, 7, 48, 91, 3),
    ])
    sdec = ",".join(section_names).encode()
    cseg = b"Sdec" + struct.pack(">I", len(sdec)) + sdec + ctabs
    casm = b"CSEG" + struct.pack(">I", len(cseg)) + cseg
    return b"CASM" + struct.pack(">I", len(casm)) + casm


def parse_casm(data):
    """Valida o bloco CASM no fim do arquivo. Retorna dict ou levanta ValueError."""
    idx = data.find(b"CASM")
    if idx < 0:
        raise ValueError("bloco CASM não encontrado")
    if idx + 8 > len(data):
        raise ValueError("CASM truncado")
    declared = struct.unpack(">I", data[idx + 4:idx + 8])[0]
    actual = len(data) - idx - 8
    if declared != actual:
        raise ValueError(f"CASM: tamanho declarado {declared} != real {actual}")
    body = data[idx + 8:]
    if not body.startswith(b"CSEG"):
        raise ValueError("CASM sem CSEG")
    cseg_len = struct.unpack(">I", body[4:8])[0]
    if cseg_len != len(body) - 8:
        raise ValueError("CSEG: tamanho declarado não bate")
    inner = body[8:]
    if not inner.startswith(b"Sdec"):
        raise ValueError("CSEG sem Sdec")
    sdec_len = struct.unpack(">I", inner[4:8])[0]
    sections = inner[8:8 + sdec_len].decode(errors="replace").split(",")
    rest = inner[8 + sdec_len:]
    ctabs = 0
    while rest:
        if not rest.startswith(b"Ctab") or len(rest) < 8:
            raise ValueError("Ctab inválido no CASM")
        n = struct.unpack(">I", rest[4:8])[0]
        ctabs += 1
        rest = rest[8 + n:]
    return {"offset": idx, "size": len(data) - idx, "sections": sections, "ctabs": ctabs}
