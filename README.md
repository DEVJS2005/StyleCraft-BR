# StyleCraft BR

Crie ritmos brasileiros **originais** em arquivo `.sty` (Yamaha SFF1) para
teclados como o **Yamaha PSR-E483** — sem comprar pack de ritmos.

## O problema

Quem toca arrocha, forró ou piseiro num PSR de entrada esbarra no mesmo
muro: os ritmos de fábrica não cobrem esses gêneros, e os packs à venda
custam caro, vêm fechados e nem sempre casam com o modelo do teclado.
Montar um style na mão exige entender SMF tipo 0, marcadores de seção,
canais de acompanhamento e o bloco CASM — documentação oficial completa
não existe.

O StyleCraft BR gera o arquivo por código, a partir de presets abertos
que qualquer pessoa pode ler, ajustar e compartilhar.

## Instalação

Requer Python 3.9+.

```bash
git clone <repositório>   # quando publicado
cd stylecraft-br
python3 -m venv .venv
.venv/bin/pip install -e .
```

Sem instalar, dá para rodar direto do código-fonte:

```bash
python3 -m pip install mido
PYTHONPATH=src python3 -m stylecraft_br list-presets
```

## Uso

```bash
# listar presets
stylecraft-br list-presets

# gerar o arrocha (140 BPM) com prévia MIDI
stylecraft-br generate --preset arrocha -o arrocha.sty --mid

# outro andamento
stylecraft-br generate --preset arrocha --bpm 132 -o arrocha-lento.sty

# validar estrutura (marcadores, seções, CASM)
stylecraft-br validate arrocha.sty

# inspecionar seções, canais e notas
stylecraft-br inspect arrocha.sty
```

### Carregar no PSR-E483

1. Copie o `.sty` para a raiz de um pendrive FAT32.
2. Conecte em **USB TO DEVICE**.
3. **SHIFT + FUNCTION** → **Load STY** → escolha o arquivo.
4. Salve num slot de style de usuário livre (346–355; sobrescreve o slot).
5. **ACMP** ligado + **SYNC START**, acorde na mão esquerda.
   **Main A** = verso leve, **Main B** = refrão cheio com metais;
   apertar a variação atual dispara a virada (Fill In).

## O que tem dentro do arquivo gerado

- SMF **tipo 0**, 4/4, marcadores `SFF1`, `SInt` e nomes exatos de seção
  (Intro A, Main A/B, Fill In AA/BB, Ending A)
- Canais de estilo **9–16**: percussão 9, bateria 10, baixo 11,
  acordes 12/13, pad 14, metais 15/16 (só na Main B)
- Partes melódicas escritas sobre o acorde-fonte **CMaj7**, para o
  teclado transpor conforme o acorde tocado
- Bloco **CASM** (CSEG/Sdec/Ctab) com regras de transposição por canal
- Vozes GM/XG-lite (kit padrão, Fingered Bass, Electric Piano,
  Nylon Guitar, Brass Section, Trumpet)

Os padrões são **originais**: nenhuma melodia de artista é copiada.
O preset `arrocha` é um exemplo; a ideia é uma biblioteca aberta de
presets (arrocha, forró, piseiro...) mantida pela comunidade.

## Ressalvas honestas

- O **CASM é formato proprietário** da Yamaha, sem especificação oficial
  pública completa. A estrutura aqui segue a documentação comunitária
  (PSR Tutorial, Jørgen Sørensen) e é validada por leitura, mas **só o
  teste no teclado confirma** se ele aceita todos os campos e se a
  transposição soa certa em todas as tonalidades e tipos de acorde.
- Vozes GM podem mapear para timbres internos diferentes do imaginado,
  principalmente kit de bateria e metais. Volume/pan podem precisar de
  ajuste por modelo.
- Sem bloco OTS: a voz da mão direita fica a selecionada no painel.
- Testado na geração/validação por software; compatibilidade real é
  confirmada modelo a modelo, com retorno de quem testa no hardware.
  Se um canal vier mudo ou trocado, abra uma issue dizendo modelo,
  seção e canal.

## Desenvolvimento

```bash
.venv/bin/pip install pytest
.venv/bin/python -m pytest
```

Estrutura: `src/stylecraft_br/` (`presets.py`, `style.py`, `casm.py`,
`inspect.py`, `cli.py`), testes em `tests/`, exemplo gerado em
`examples/`.

## Licença

CC BY-NC 4.0 (uso não comercial, alteração livre com crédito) — veja [LICENSE](LICENSE). Use, modifique e compartilhe os ritmos
gerados livremente.

## Instalação fácil

Windows: clique duas vezes em `instalar.bat`.
Linux/macOS: `bash instalar.sh`.

Depois gere o ritmo:

```bash
PYTHONPATH=src python3 -m stylecraft_br generate --preset arrocha -o arrocha.sty --mid
PYTHONPATH=src python3 -m stylecraft_br validate arrocha.sty
```

Copie `arrocha.sty` para a raiz de um pendrive FAT32, conecte no USB TO DEVICE do PSR-E483, SHIFT+FUNCTION, Load STY, salve num slot livre 346-355.
