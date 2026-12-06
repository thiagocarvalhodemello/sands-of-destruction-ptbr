# Sands of Destruction (USA) — Tradução para Português Brasileiro (pt-BR)

- **Jogo:** Sands of Destruction (USA)
- **Plataforma:** Nintendo DS
- **ID do Jogo:** `YSLE` (`SANDSOFDESTR`)
- **Idioma:** Português Brasileiro (`pt-BR`)
- **Versão do Patch:** `1.1`
- **Arquivo de Patch:** `Sands of Destruction (USA) [pt-BR].xdelta` (`190.346` bytes)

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
- **Tamanho:** `190.346` bytes
- **CRC32:** `68dd2f49`
- **MD5:** `8b040eded5bdd2fe2aa6b33f3886ba44`
- **SHA-1:** `3ac5f737b976cbc02d7f0d6b9c538942009dcbb8`
- **SHA-256:** `d566d7b5f4ef7190941264d1ce45cb3da15235d49cb24f810e8e2d76a20bde99`

### ROM Aplicada (Resultado Esperado)
- **Tamanho:** `232.867.464` bytes
- **CRC32:** `4345cdd8`
- **MD5:** `e4c9a7e6ea3122c8fbdf1a6d0fedb406`
- **SHA-1:** `48b574cb1569e45038316d616f5d9656b34cdbe1`
- **SHA-256:** `94d37d79e0ec030b5c0b14daf1ae2d747ed6ff6e8658baeef7b5b58c4c8fd882`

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
- `tools/arm9_patch.py` — aplica 13 patches binários no `ARM9` para desativar o parser Shift-JIS de 2 bytes, usar `ldrb` sem sinal nas rotinas de medição/renderização de texto e inicializar a fonte em CP1252.
- `tools/menu_gfx.py` — traduz os gráficos de menus (`NCBR`/`NCGR` 4bpp) nos arquivos `data/25.iear`, `27.iear`, `37.iear`, `38.iear`, `39.iear`, `41.iear`, `43.iear`, `44.iear`, `47.iear` e `49.iear` (Tela Título, Opções, Menu Principal, Botões, Inventário, Lojas/Pousada/Ferreiro, Salvar/Carregar, Game Over, Customização e Frases).
- `tools/validate.py` — validador automático de cobertura, CP1252, mapa de glifos NFTR, integridade de tags (`{STR0}`, `{NUM0}`, `{NUM1}`, `{C*}`, `{/C}`), quebras `\r\n`, limite de 3 linhas / 30 caracteres e largura máxima de `180 px` na fonte `5x11`.
- `tools/build.py` — constrói `build/Sands of Destruction (pt-BR).nds`, gera previews em `build/menu_preview/` e valida o `ARM9`, menus e dados recarregados.

Comandos para validar e reconstruir:

```bash
python -m tools.validate
python -m tools.build
```

---

## Limitações Conhecidas

- **Vídeos pré-renderizados (`.mods`) e áudios dublados (`.sad`):** permanecem em inglês.
- **Gráficos com texto embutido (`NCGR`/`NCBR`):** os menus principais, opções, botões, inventário, lojas, telas de salvar/carregar e game over foram traduzidos para pt-BR; logotipos da tela título (`Sands of Destruction`) e gráficos exclusivos do modo multiplayer/Wi-Fi (`data/08.iear`) ou efeitos de batalha (`CRITICAL`, `GOOD!`, etc.) mantêm a arte original.
- **Siglas de interface (`HP`, `SP`, `BP`, `CP`, `EXP`, `LV`, `STR`, `VIT`, `AGI`, `WIS`, `ATK`, `DEF`, `SATK`, `G`):** mantidas em consonância com os ícones e rótulos gráficos originais do jogo.
