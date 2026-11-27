# projeto.json

Um arquivo por vídeo. Tempos em segundos **do bruto principal**, salvo quando indicado; o motor converte para a linha do tempo final depois dos cortes. Para dar um tempo já na linha final, use `{"tl": 12.5}`.

## Sumário
- Base: `name`, `main`, `words`, `fps`, `segs`, `look`
- Legenda da fala: `first`, `fix`, `emp`, `ends`, `keepcap`
- Títulos fixos: `titles`
- Imagem: `shots`, `broll`, `photos`, `focus`, `zones`, ajustes
- Som: `audio`

## Base
| campo | o que é |
|---|---|
| `name` | apelido curto; vira o nome dos arquivos em `audio/` |
| `main` | caminho do vídeo com a fala |
| `words` | JSON da transcrição (`audio/<nome>.json`); omita para vídeo sem fala |
| `fps` | padrão `"30000/1001"`; use `"24000/1001"` se a fonte for 23,976 |
| `segs` | trechos mantidos: `[[início, fim], ...]`, em ordem de exibição (pode reordenar). Omitido = vídeo inteiro |
| `look` | `false` = só texto sobre vídeo já editado (sem cor, zoom, vinheta nem efeitos sonoros) |

## Legenda da fala
Os índices são os números impressos por `transcribe.py`.

- `first`: primeira palavra legendada (as anteriores ficam sem legenda, por exemplo sob o título-gancho).
- `fix`: correções. `{"128": ["ônibus", 1]}` troca a palavra 128; `["CadÚnico", 2]` junta duas palavras numa; `[null, 3]` apaga três.
- `emp`: destaques. `{"28": [2, "o"]}` = duas palavras a partir da 28 na classe `o`. Um ou dois destaques por frase.
- `ends`: lista dos índices em que cada frase termina. Sem ela, o motor quebra por pontuação e pausa, o que serve para rascunho; para entrega, defina à mão — frase boa tem de 2 a 7 palavras e não termina em "que", "de", "e".
- `keepcap`: palavras que mantêm maiúscula (nomes próprios). Deus, Jesus, Senhor, Sansão, Pereira, São e Paulo já estão.

Palavras cujo tempo cai num trecho cortado somem sozinhas.

## Títulos fixos (`titles`)
Para gancho, crédito, versículo e texto de vídeo sem fala.
```json
{"ready": true, "dark": true, "to": 5.0, "cy": 1360,
 "lines": [["m","o que ninguém"],["o","te contou"],["b","sobre a lei"]]}
```
- `from` / `to`: quando entra e sai (omitidos = começo / fim).
- `ready`: já está na tela no primeiro quadro (é a capa do vídeo).
- `dark`: escurece a base sob o título e esconde a legenda da fala enquanto ele está na tela.
- `cy`: centro vertical (1920 de altura). `step`: intervalo entre palavras na entrada.

## Imagem
- `shots`: `[[tempo, zoom, "soft"|"flash"], ...]`. Alterne 1.00 com 1.07–1.16 nas viradas de frase. Coloque um plano em cada emenda de `segs` para esconder o pulo.
- `broll`: `{"file", "ss" (início no clipe), "speed" (0.5 = câmera lenta), "at" (tempo do principal), "dur"}`. A voz continua por baixo.
- `photos`: `{"file", "label", "from", "to"}` — foto em placa arredondada sobre ela mesma desfocada, com etiqueta verde.
- `focus`: `{"points": [[tempo, desfoque], ...], "glasses_from": tempo}`. Desfoque de 0 a ~45; o último ponto deve ser 0 e marca o instante do foco final (com clarão e batida). O som fica abafado enquanto a imagem está fora de foco. `glasses_from` é opcional: os óculos surgem ali e chegam à câmera no foco final.
- `zones`: `[[de, até, cy], ...]` — altura do texto por faixa de tempo, para planos em que o rosto muda de lugar.
- Ajustes: `cy_main` (1270), `cy_cover` (1320, texto sobre cobertura e fotos), `zoom_center_y` (700; altura do rosto), `eq` (cor), `sharpen` (0.25 para fonte de celular; maior para arquivo de WhatsApp), `vignette` (0.24), `text_shade` (0.30; escurecimento leve sob o texto, 0 para desligar), `min_word` (0.75), `halo` (0.36), `accent` (`[200,242,10]`).

## Som (`audio`)
- `lufs`: alvo da voz (padrão -14).
- `isolate`: `true` ou fração (0.9 = 90% voz isolada + 10% original). Use em gravação com eco ou ruído; o atraso do isolador é compensado.
- `sfx`: `false` desliga chiados e batidas.
- `music`, `music_db` (padrão -27), `music_at`: trilha enviada por quem pediu, baixa sob a voz, com fade.
