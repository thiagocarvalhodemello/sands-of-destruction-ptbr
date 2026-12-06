# Sands of Destruction (USA) — Tradução para Português Brasileiro (pt-BR)

- **Jogo:** Sands of Destruction (USA)
- **Plataforma:** Nintendo DS
- **ID do Jogo:** `YSLE` (`SANDSOFDESTR`)
- **Idioma:** Português Brasileiro (`pt-BR`)
- **Versão do Patch:** `1.0`
- **Arquivo de Patch:** `Sands of Destruction (USA) [pt-BR].xdelta` (`170.243` bytes)

---

## Escopo da Tradução

Todo o texto jogável da versão americana foi traduzido para o português brasileiro seguindo um glossário unificado (`translation/glossary.md`), com adaptação de fontes para suportar integralmente a acentuação do português (`áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇªº`):

| Categoria | Arquivo(s) na ROM | Entradas |
| --- | --- | ---: |
| Diálogos e eventos da história | `data/31.iear`, `data/31a.iear`, `data/31b.iear` (292 cenas) | 5.665 |
| Mensagens de sistema, save, loja e customização | `data/04.iear` (`[5]`, `[8]`, `[11]`) | 235 |
| Locais e mapa | `data/04.iear` (`[6]`) | 131 |
| Perfis e biografias dos personagens | `data/04.iear` (`[13]`) | 186 |
| Frases (Quips), bônus e descrições | `data/04.iear` (`[7]`) | 377 |
| Ataques e combos | `data/04.iear` (`[10]`) | 257 |
| Habilidades vitais e descrições | `data/04.iear` (`[12]`) | 129 (pares) |
| Itens, armas, armaduras e acessórios | `data/04.iear` (`[14]`) | 585 (pares) |
| Prompts de campo e efeitos de itens | `data/32.iear` (`[16]`, `[17]`) | 95 |
| Comandos e imunidades em batalha | `Overlay 2` | 29 |
| Inimigos, habilidades e efeitos em combate | `ParameterData/NC_player.str` | 1.113 novas únicas (2.434 slots preenchidos com vínculo ao `04.iear`) |

**Total validado:** `9.234` entradas de tradução verificadas (`0` erros de codificação, tags de controle ou largura de caixa de diálogo).

### Fontes NFTR Modificadas (`data/03.iear`)
- `03.iear[1]` (`5x9`, 1bpp), `03.iear[2]` (`4x9`, 1bpp) e `03.iear[3]` (`5x11`, 1bpp):
  - Codificação ajustada/mantida em **CP1252** (`encoding = 3`) usando o leitor nativo `NNSi_G2dGetCharCodeCP1252` da NITRO-SDK.
  - Adicionados 28 glifos desenhados em pixel art combinando com o traço original (`áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇªº`) + tabelas `HDWC`/`PAMC` atualizadas.

---

## Verificação de Arquivos (Checksums)

Certifique-se de aplicar o patch **somente** sobre uma ROM limpa americana (`Sands of Destruction (USA).nds`) com os hashes abaixo:

### ROM Original (`Sands of Destruction (USA).nds`)
- **Tamanho:** `268.435.456` bytes (256 MiB)
- **CRC32:** `29c604ef`
- **MD5:** `e511c35a6b354b0488c09077dfe57993`
- **SHA-1:** `6cd068f364eb235d7e2462bd5043c914ca5dd0e6`
- **SHA-256:** `6bdcd33fbe2b3c09b6fdc8d1c9025d8e4ff28fd66ed323b01e52fa02652117eb`

### Patch (`Sands of Destruction (USA) [pt-BR].xdelta`)
- **Tamanho:** `170.243` bytes
- **CRC32:** `44f3ffab`
- **MD5:** `ebac4a188f1728c66505d8ae2719a166`
- **SHA-1:** `62801a2b30e95b59048c62dc16f6dfcfdcd01f43`
- **SHA-256:** `93d20189d16f2ca3235487d6f032a562379fc615f003bc5133afa109e4cff004`

### ROM Aplicada (Resultado Esperado)
- **Tamanho:** `232.867.464` bytes
- **CRC32:** `6347891a`
- **MD5:** `39a8b5d6e9d1d2c658d75fa9e57680ab`
- **SHA-1:** `1861ed24e7bc153896b73522e05fcd733621cb57`
- **SHA-256:** `fdf8997c18250d6edf45d3df1386c2e018a0516201bb5385009d8b964e8f76b2`

---

## Como Aplicar o Patch

### Opção 1: Delta Patcher (Windows / Linux / macOS — Interface Gráfica)
1. Baixe o **Delta Patcher** (ou **xdelta UI**).
2. Em **Original file**, selecione a ROM limpa `Sands of Destruction (USA).nds`.
3. Em **XDelta patch**, selecione `Sands of Destruction (USA) [pt-BR].xdelta`.
4. Clique em **Apply patch** e aguarde a mensagem de conclusão.
5. Abra a ROM gerada no seu emulador (melonDS, DeSmuME) ou flashcard.

### Opção 2: Linha de Comando (`xdelta3`)
No Windows (PowerShell/CMD), Linux ou macOS com `xdelta3` instalado:

```bash
xdelta3 -d -s "Sands of Destruction (USA).nds" "Sands of Destruction (USA) [pt-BR].xdelta" "Sands of Destruction (pt-BR).nds"
```

---

## Notas Técnicas e Reconstrução (`tools/`)

Todo o projeto pode ser validado e reconstruído a partir dos arquivos JSON em `translation/` (requer Python 3 com `ndspy` e `Pillow`):

- `tools/iear.py` — parser e reempacotador de arquivos `.iear` (com preservação de alinhamento de 16 bytes, `JTBL` e rodapé `ENDT`).
- `tools/nftr.py` — parser/serializador NFTR v1.01 e gerador de glifos CP1252 pt-BR.
- `tools/text_formats.py` — parsers/serializadores para os 5 formatos de texto da ROM (Formato A, Formato B com tags e pesos de comprimento, listas terminadas em nulo, slots de 64 bytes em `NC_player.str` e strings in-place do `Overlay 2`).
- `tools/extract.py` — extração completa dos textos da ROM original para `translation/`.
- `tools/validate.py` — validador automático de cobertura, CP1252, mapa de glifos NFTR, integridade de tags (`{STR0}`, `{NUM0}`, `{NUM1}`, `{C*}`, `{/C}`), quebras `\r\n`, limite de 3 linhas / 30 caracteres e largura máxima de `180 px` na fonte `5x11`.
- `tools/build.py` — constrói `build/Sands of Destruction (pt-BR).nds` e valida os dados recarregados.

Comandos para validar e reconstruir:

```bash
python -m tools.validate
python -m tools.build
```

---

## Limitações Conhecidas

- **Vídeos pré-renderizados (`.mods`) e áudios dublados (`.sad`):** permanecem em inglês.
- **Gráficos com texto embutido (`NCGR`/`NCBR`):** logotipos da tela título, botões ilustrados e alguns cabeçalhos gráficos permanecem com a arte original.
- **Siglas de interface (`HP`, `SP`, `BP`, `CP`, `EXP`, `LV`, `STR`, `VIT`, `AGI`, `WIS`, `ATK`, `DEF`, `SATK`, `G`):** mantidas em consonância com os ícones e rótulos gráficos originais do jogo.
