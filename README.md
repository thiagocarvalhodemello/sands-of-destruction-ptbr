# Sands of Destruction (USA) — Tradução para Português Brasileiro (pt-BR)

- **Jogo:** Sands of Destruction (USA)
- **Plataforma:** Nintendo DS
- **ID do Jogo:** `YSLE` (`SANDSOFDESTR`)
- **Idioma:** Português Brasileiro (`pt-BR`)
- **Versão do Patch:** `Final (revisão completa)`
- **Arquivo de Patch:** `sands_of_destruction_ptbr_final.xdelta` (`1.218.635` bytes)
- **Crédito:** Traduções: TheNobre (tela de título e banner do DS)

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

### Revisão final

Sobre a tradução de texto, a revisão final fez uma auditoria completa da ROM e corrigiu/completou o restante:

- **Texto faltante corrigido:** 321 slots de `ParameterData/NC_player.str` (incluindo "Special Attack" → "Ataque Especial" e 13 descrições que estavam em japonês na ROM USA) e 135 textos de debug em `data/04.iear`.
- **Crash do Customizar corrigido:** a tela travava ao abrir na tradução anterior; agora abre normalmente, com os rótulos em português (ATQ/PRE/ACERT./ENCAD./HABIL./BÔNUS/POD/NÍVEL/CADEIA/TRAÇO).
- **429 subarquivos gráficos redesenhados** em fonte legível: tela de título com o crédito "Traduções: TheNobre", menu principal, Grupo, Inventário, Customizar, Opções, HUD, loja completa (Comprar/Vender/Sair centralizados e abas do Vender — Tudo/Itens/Armas/Armaduras/Materiais), tela de Resultado/Espólios ("MÁX. COMB. 01 VEZES", PRÓX.), FIM DE JOGO e a pílula "B Voltar".
- **398 placas de locais** traduzidas mantendo fundo, caixa e ícone originais — só o texto muda.
- **Menu Wi-Fi/sem fio traduzido** (estava em japonês): Sim/Não/Confirmar/Excluir/Voltar, Batalha Sem Fio, Batalha Wi-Fi, Criar Grupo, Participar, Lista de Amigos, Registrar Código etc.
- **Palavras de batalha em português:** CADEIA, BLOQUEIO, ESQUIVA, CRÍTICO, ATRASO, FUGIR, VOANDO, ERROU, BOM!, LEGAL!!, ÓTIMO!!!, EXCELENTE!!!! e VEZES (no lugar de HIT/HITS).
- **Créditos finais com os cargos em português** (69 cargos).
- **Cena final legendada em pt-BR** com o áudio original preservado — é o único dos 8 vídeos do jogo que tem fala; os demais não têm fala nem texto para legendar.
- **Banner do DS** com "Sands of Destruction / Tradução PT-BR / Traduções: TheNobre", mantendo o ícone original.

### Fontes NFTR Modificadas (`data/03.iear`)
- `03.iear[1]` (`5x9`, 1bpp), `03.iear[2]` (`4x9`, 1bpp) e `03.iear[3]` (`5x11`, 1bpp):
  - Codificação ajustada/mantida em **CP1252** (`encoding = 3`) usando o leitor nativo `NNSi_G2dGetCharCodeCP1252` da NITRO-SDK.
  - Adicionados 28 glifos desenhados em pixel art combinando com o traço original (`áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇªº`) + tabelas `HDWC`/`PAMC` atualizadas.

---

## Verificação de Arquivos (Checksums)

Certifique-se de aplicar o patch **somente** sobre uma ROM limpa americana (`Sands of Destruction (USA).nds`) com os hashes abaixo. O patch recusa ROM errada ou já traduzida.

### ROM Original (`Sands of Destruction (USA).nds`)
- **Tamanho:** `268.435.456` bytes (256 MiB)
- **CRC32:** `29c604ef`
- **MD5:** `e511c35a6b354b0488c09077dfe57993`
- **SHA-1:** `6cd068f364eb235d7e2462bd5043c914ca5dd0e6`
- **SHA-256:** `6bdcd33fbe2b3c09b6fdc8d1c9025d8e4ff28fd66ed323b01e52fa02652117eb`

### Patch (`sands_of_destruction_ptbr_final.xdelta`)
- **Tamanho:** `1.218.635` bytes
- **CRC32:** `29c4ddd8`
- **MD5:** `85fb8acada888b67a4afffcb470c48f8`
- **SHA-1:** `bc5fb8b1eb34b3181c52dd42528f83837b1c2d03`
- **SHA-256:** `d5f4e8cf5b994d71f1435ed863ea96083c9856b169a987f3e8bd60c3ac36aa50`

### ROM Aplicada (Resultado Esperado)
- **Tamanho:** `232.834.028` bytes
- **CRC32:** `15b145d2`
- **MD5:** `a8c1dac84332bd07e06ad3823ab0efae`
- **SHA-1:** `9b70b2ba9963bd4dff2e7e5e1f9146f01eb8267b`
- **SHA-256:** `3b85c0a69380b4795bb6b67b06db46f4d84aade7095a547b8d8b21b48782a9a8`

---

## Como Aplicar o Patch

### Opção 1: Delta Patcher (Windows / Linux / macOS — Interface Gráfica)
1. Baixe o **Delta Patcher** (ou **xdelta UI**).
2. Em **Original file**, selecione a ROM limpa `Sands of Destruction (USA).nds`.
3. Em **XDelta patch**, selecione `sands_of_destruction_ptbr_final.xdelta`.
4. Clique em **Apply patch** e aguarde a mensagem de conclusão.
5. Abra a ROM gerada no seu emulador (melonDS, DeSmuME) ou flashcard.

### Opção 2: Linha de Comando (`xdelta3`)
No Windows (PowerShell/CMD), Linux ou macOS com `xdelta3` instalado:

```bash
xdelta3 -d -s "Sands of Destruction (USA).nds" "sands_of_destruction_ptbr_final.xdelta" "Sands of Destruction (pt-BR).nds"
```

---

## Notas Técnicas e Reconstrução (`tools/`)

Todo o projeto pode ser validado e reconstruído a partir dos arquivos JSON em `translation/` (requer Python 3 com `ndspy` e `Pillow`):

- `tools/iear.py` — parser e reempacotador de arquivos `.iear` (com preservação de alinhamento de 16 bytes, `JTBL` e rodapé `ENDT`).
- `tools/nftr.py` — parser/serializador NFTR v1.01 e gerador de glifos CP1252 pt-BR.
- `tools/text_formats.py` — parsers/serializadores para os 5 formatos de texto da ROM (Formato A, Formato B com tags e pesos de comprimento, listas terminadas em nulo, slots de 64 bytes em `NC_player.str` e strings in-place do `Overlay 2`).
- `tools/extract.py` — extração completa dos textos da ROM original para `translation/`.
- `tools/arm9_patch.py` — aplica 13 patches binários no `ARM9` para desativar o parser Shift-JIS de 2 bytes, usar `ldrb` sem sinal nas rotinas de medição/renderização de texto e inicializar a fonte em CP1252.
- `tools/menu_gfx.py` — traduz os gráficos de menus (`NCBR`/`NCGR` 4bpp) nos arquivos `data/25.iear`, `27.iear`, `37.iear`, `38.iear`, `39.iear`, `41.iear`, `43.iear`, `44.iear`, `47.iear` e `49.iear` (Tela Título, Opções, Menu Principal, Botões, Inventário, Lojas/Pousada/Ferreiro, Salvar/Carregar, Game Over, Customização e Frases). Na revisão final, os gráficos foram redesenhados em fonte legível em 20 arquivos `.iear` (429 subarquivos, incluindo as 398 placas de locais, o menu Wi-Fi, as palavras de batalha e os cargos dos créditos), a cena final (`movie/m03U.mods`) foi legendada com o áudio original preservado e o banner do DS ganhou o crédito da tradução.
- `tools/validate.py` — validador automático de cobertura, CP1252, mapa de glifos NFTR, integridade de tags (`{STR0}`, `{NUM0}`, `{NUM1}`, `{C*}`, `{/C}`), quebras `\r\n`, limite de 3 linhas / 30 caracteres e largura máxima de `180 px` na fonte `5x11`.
- `tools/build.py` — constrói `build/Sands of Destruction (pt-BR).nds`, gera previews em `build/menu_preview/` e valida o `ARM9`, menus e dados recarregados.

Comandos para validar e reconstruir:

```bash
python -m tools.validate
python -m tools.build
```

---

## Limitações Conhecidas

- **Vídeos pré-renderizados (`.mods`):** a cena final, único vídeo com fala, está legendada em pt-BR com o áudio original preservado; os outros 7 vídeos não têm fala nem texto para legendar. As vozes originais do jogo foram mantidas.
- **"LV.UP!"** sobre os números na tela de Resultado é do original e foi mantido.
- **Customizar:** o acento de NÍVEL/BÔNUS corta na janela da tela (lê NIVEL/BONUS) e algumas sub-abas/categorias em japonês seguem como estavam.
- **Legenda da cena final:** a fala da Morte ficou fiel ao áudio ("Nosso mundo...") e "Acta est fabula" foi mantido em latim, como no original.
- **Siglas de interface (`HP`, `SP`, `BP`, `CP`, `EXP`, `LV`, `G`):** mantidas em consonância com os ícones e rótulos gráficos originais do jogo. Os atributos foram adaptados (FOR/VIT/AGI/SAB e ATQ/DEF/PRE/EVA).

---

**Traduções: TheNobre**

<img width="1280" height="720" alt="sands_of_destruction_banner_ptbr" src="https://github.com/user-attachments/assets/f29496ce-5a7b-452f-ae3b-84ade0f9006f" />

