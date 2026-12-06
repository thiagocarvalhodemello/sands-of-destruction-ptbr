# Glossário Oficial de Localização — Sands of Destruction (pt-BR)

## 1. Personagens e Entidades Principais (Manter Canônicos)
- **Kyrie** -> `Kyrie`
- **Morte** -> `Morte`
- **Taupy** -> `Taupy` (apelido para Kyrie: *"The Kid"* -> *"Garoto"* ou *"Moleque"*)
- **Agan** -> `Agan`
- **Naja** -> `Naja`
- **Rhi'a** -> `Rhi'a`
- **Muffy** -> `Muffy`
- **Agni** -> `Agni` (Tio Agni / Uncle Agni)
- **Lacerta** -> `Lacerta`
- **Yurlungur** -> `Yurlungur`
- **The Creator** -> `O Criador`
- **Crimson Sun** -> `Sol Carmesim`

## 2. Facções, Raças e Conceitos do Mundo
- **World Annihilation Front** -> `Frente de Aniquilação Mundial` (ou `Frente` quando abreviado)
- **Salvation Committee** -> `Comitê de Salvação` (ou `Comitê`)
- **Golden Lions** -> `Leões Dourados`
- **Sand Tribe** -> `Tribo da Areia`
- **Feral / Ferals** -> `Feral` / `Ferais`
- **Human / Humans** -> `Humano` / `Humanos`
- **Half-Blood** -> `Meio-Sangue`
- **Dragonkin** -> `Draconiano` (fem. `Draconiana`)
- **Ursa Minor** -> `Ursa Menor`
- **Silverwolf** -> `Lobo Prateado`
- **Beastlord / Beastlords** -> `Lorde das Feras` / `Lordes das Feras`
- **Primal Lords** -> `Lordes Primais`
- **Destruct / The Destruct** -> `Destruidor` / `O Destruidor`
- **Destruct Code** -> `Código da Destruição`
- **Sandsea** -> `Mar de Areia`

## 3. Lugares Comuns (Manter nomes próprios, traduzir termos genéricos)
- **Hamlet of Barni** -> `Vilarejo de Barni` (ou `Barni`)
- **Viteau** -> `Viteau`
- **Garragis Wastes** -> `Ermos de Garragis`
- **Sphir Meadows** -> `Prados de Sphir`
- **Albion Greenwood** -> `Bosque de Albion`
- **Tanner Plateau** -> `Planalto de Tanner`
- **Hall of Illusion** -> `Salão da Ilusão`
- **Whale Boneyard** -> `Cemitério de Baleias`
- **General Store** -> `Loja Geral` / `Armazém`
- **Pub** -> `Taverna`
- **Wharf** -> `Cais`
- **Arsenal** -> `Arsenal`
- **Cellblock** -> `Bloco de Celas`

## 4. Termos de Sistema, Combate e Stats
- **Manter siglas gráficas de interface**: `HP`, `SP`, `BP`, `CP`, `EXP`, `LV`, `G` (ouro), `STR`, `VIT`, `AGI`, `WIS`, `ATK`, `DEF`, `SATK`, `SDEF` (ou usar `FOR`/`SAB` apenas em prosa longa se claro, mas em labels curtos manter `STR`, `VIT`, `AGI`, `WIS`, `HP`, `SP`, `BP`, `CP`, `EXP`, `LV`, `G` para bater com os ícones do HUD!).
- **Battle Points** -> `Pontos de Batalha (BP)`
- **Customization Points** -> `Pontos de Customização (CP)`
- **Quip / Quips** -> `Frase` / `Frases` (ou `Lema` — usar `Frase` / `Frases` de forma consistente!)
- **Blow Attack** -> `Ataque Pesado`
- **Flurry Attack** -> `Ataque Rápido`
- **Blood Skills** -> `Hab. de Sangue` (ou `Habilidades de Sangue` em textos longos)
- **Life Skills** -> `Hab. Vitais` (ou `Habilidades Vitais` em textos longos)
- **Skills/Items** -> `Habilid./Itens`
- **Defend** -> `Defesa` / `Defender`
- **Back** -> `Voltar`
- **Items** -> `Itens`
- **First Strike** -> `Ataque Inicial`
- **Ambushed** -> `Emboscada`
- **Critical** -> `Crítico`
- **Cust. Gauge** -> `Barra de Cust.`
- **Voice** -> `Voz`
- **Equip / Unequipped** -> `Equipar` / `Desequipado`

## 5. Status Negativos e Elementos
- **Fire / Water / Earth / Air** -> `Fogo` / `Água` / `Terra` / `Ar`
- **Non-Elemental** -> `Sem Elemento` (ou `Neutro`)
- **Blade / Blunt / Gun** -> `Lâmina` / `Impacto` / `Tiro`
- **Physical / Elements** -> `Físico` / `Elementos`
- **Venom** -> `Veneno`
- **Bind** -> `Prisão`
- **Stone** -> `Pedra` (Petrificação)
- **Stun** -> `Atordoar` / `Atordoado`
- **Sleep** -> `Sono`
- **Addle** -> `Confusão`
- **Doom** -> `Ruína`
- **KO** -> `KO` / `Nocaute`
- **Weaken** -> `Fraqueza`
- **Shave** -> `Corte` (ou `Dreno`)
- **Debuffs** -> `Penalidades` (ou `Penalid.`)
- **Toss** -> `Arremessar` / `Lançar`
- **Regen HP** -> `Regen. HP`

## 6. Regras Técnicas Obrigatórias
1. **Caracteres permitidos**: Apenas ASCII imprimível + os 28 caracteres pt-BR suportados (`áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇªº`). Nunca usar aspas curvas (`“”‘’`), travessões (`—–`) ou reticências Unicode (`…`) — usar `"`, `'`, `--`, `...`.
2. **Tags de controle (Format B)**: Preservar exatamente `{STR0}`, `{NUM0}`, `{NUM1}`, `{C2}`, `{C4}`, `{C6}`, `{C7}`, `{C8}`, `{/C}`.
3. **Quebras de linha**: Em Format B (`31*.iear` e `04_system.json`), usar sempre `\r\n` (nunca `\n` isolado).
4. **Limites de diálogo (`translation/dialogue/batch_*.json`)**:
   - **Máximo de 3 linhas** por entrada (`\r\n`).
   - **Máximo de 30 caracteres por linha** (excluindo tags `{C*}`, `{/C}`; `{STR0}` conta ~10 chars, `{NUM0}` ~6 chars).
5. **Limites fixos**:
   - `nc_player.json`: máximo **63 bytes** em CP1252 por string.
   - `ov2_battle` em `32_and_ov2.json`: respeitar estritamente `max_len` bytes em CP1252.
6. **Tom e estilo**: Português brasileiro natural, fluente e expressivo, fiel à personalidade de cada personagem (Kyrie: educado/sincero; Morte: impetuosa/decidida; Taupy: durão/leal; Agan: malandro/descontraído; Naja: formal/contido; Rhi'a: serena/enigmática; Ferais: arrogantes/autoritários).
