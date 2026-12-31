# Visita Itaim Paulista (05/12/2026)

- `sel.txt`: clipes usados, na ordem, com início e fim (s) no bruto. Cada trecho foi levado a 1080x1920, 29,97 fps, som com loudnorm -20, e todos foram concatenados em `montagem.mov`, que é o `main` do projeto.
- `projeto.json`: títulos, planos e som (o motor é `scripts/editor.py`).
- Bairros: clube = Vila Curuça (IMG_4955–4966); campo = Jardim das Oliveiras (IMG_4967–4981). Sala de informática (IMG_5002–5006) ficou fora.

# Telecentro (05/12/2026)

- `sel_tc.txt` e `projeto_tc.json`: vídeo separado do telecentro (IMG_5001–5010, sem a 5004, que tem 0,8 s). O bairro não foi confirmado, então não aparece na tela.

# Final da Copa do Piscinão Ninica, stories (05/12/2026)

- `sel_fn.txt` e `projeto_fn.json`. "FOTO" = foto IMG_5054 (2,8 s, sem som). Gravado no mesmo ponto do clube da Vila Curuça.
- v2: `sel_fn2.txt` e `projeto_fn2.json`, com clipes do Drive (IMG_5045 virada 180°, IMG_5080 girada 90°). Legendas das falas em `titles`.
- v3: `sel_fn3.txt` (5ª coluna 1 = mantém o som; 0 = mudo) e `projeto_fn3.json`. Sem foto e sem "homenagem"; entra a IMG_5076 (troféu levantado).

# Projeto de cultura e esporte (Instituto Iasme e Associação Esportiva Mascote), stories

- `sel_ia.txt` (4ª coluna 1 = mantém o som) e `projeto_ia.json`. Clipes da subpasta do Drive (IMG_5084–5098), gravados às 14h15–14h25.

# Final da Copa, feed (v1)

- `feed.py` monta `montagem_feed.mov` (falas com som, demais clipes mudos), as coberturas e as legendas, e grava `projeto_feed.json`.

# Natal Solidário, Jardim Ganhembu (stories v1)

- `natal_st.py` monta a sequência (tudo mudo) e grava `projeto_natal_st.json`. Primeira leva: IMG_5105–5120.

# Compilado da agenda de 05/12, feed (v1)

- `mapa3d.py` desenha o mapa 3D (distritos de SP do repositório codigourbano/distritos-sp; carrinho com o rosto do vereador: Itaim Paulista → São Miguel → Jd. Ganhembu, ponto aproximado). `sfx.py` sintetiza os efeitos (motor, buzina, whoosh, pop, ding), mixados só no trecho do mapa e abaixados quando ele fala.
- `compilado.py` monta a sequência (fala do 5142 conduzindo, dia em ordem cronológica no meio), põe a legenda logo abaixo do pescoço quando ele aparece (rosto detectado; 5072 fixo em 1130) e grava `projeto_compilado.json`.
- v2: fundo do mapa em azul-escuro com degradê e malha quadriculada sutil (`mapa3d.py` gera `mapa3d_azul.mov`; `projeto_compilado2.json`).

# Final da Copa, feed (v2)

- `feed2.py`: igual ao v1, mas abre com gancho de áudio (IMG_5076 24,0–27,3 s, "é campeão!" com o troféu erguido) e o título "final da Copa do Piscinão Ninica" já na tela, com flash e zoom. Legendas de quem fala na câmera ficam logo abaixo do pescoço (rosto detectado; 5072 fixo em 1130); sobre coberturas, continuam em 1400.
- Padrão para os próximos vídeos de feed: abrir com áudio forte + título nos 3 primeiros segundos.

# Final da Copa, feed (v3)

- `feed3.py`: abre com FALA desde o primeiro quadro: locutor (IMG_5045 6,85–11,2 s, "é um vereador que está junto com a gente, junto com a comunidade") sobre o troféu erguido (5076 24,0 s), título no alto (cy 620) nos 3,2 s iniciais. O resto da fala do locutor (11,2–15,0) segue no lugar de antes.
- Padrão de feed: o gancho tem de ser FALA desde o começo (não só som ambiente) + título nos 3 primeiros segundos.

# Visita com a chefe de gabinete, stories (v1)

- `chefe.py`: só imagens (mudo), priorizando os takes em que a chefe de gabinete aparece (moça de cabelo comprido e blazer azul-marinho): Jardim das Oliveiras (4970, 4971, 4979-4981) e telecentro (5001, 5002, 5005, 5007, 5010). Grava `projeto_chefe.json`.

# Final da Copa, feed (v4)

- `feed4.py`: falas emendadas, com intervalos curtos. Locutor contínuo (5045 6,85–15,0) com coberturas; vereador (5072 6,6–21,4); organizador (5072 22,05–28,2); vereador (5080); fecha com 3 s de troféu (5076 17,4). Saíram os trechos mudos 5032, 5033, 5041, 5075 e 5077; 40 s.
- v2 (`chefe2.py`): a chefe de gabinete é a Jessica. Entram as imagens dela no Ninica, entregando medalhas e placas (5061 0–4,5; 5048 0–3; 5073 5,5–11), com o título "final da Copa do Piscinão Ninica"; 42,5 s.

# Natal Solidário, fotos e vídeos da pasta do Drive (v1)

- Pasta 16T7PevaMEYeQG3AXFb_ZSUGJSydT4-44: 169 HEIC, 65 fotos do WhatsApp, 4 vídeos (sem fala aproveitável). `conv_natal.py` converte as HEIC e gera as folhas de contato; `natal_fotos.py` monta (fotos com pan lateral, tudo mudo), priorizando grupos grandes, multidão em volta do Papai Noel e presentes. Não há foto da mesa de comida na pasta.

# CPI dos Grandes Devedores, última reunião do ano (v1)

- Vídeo já editado (Drive 12Ak7ge85hvINqLILZHDfeZUvhQGQpF1R, com trilha); só ganhou títulos em `projeto_cpi.json` (`main` = o próprio vídeo em ProRes). Títulos de 5,3 bi e 2027 ficam no alto (cy 620/400) para não cobrir a placa "Presidente".
- mensagem-evento-15-anos-v1: ev_h.py (horizontal 1920x1080, cortes de respiro/gagueira via ev_keep.json, legendas e títulos)
- natal-solidario-ganhembu-feed-v2: natal_feed3.py (entrevista IMG_5140 com Andreza e Dona Sônia, sem mapa)
- natal-solidario-ganhembu-feed-v3: natal_feed3.py + colagem.py (mais sobreposição, colagens em carrossel)
- forca-jovem-sabado-domino-feed-v1: fj.py (IMG_5395, dominó na Força Jovem)
- perdao-feed-legendado: perdao.py (legendas e títulos sobre a edição original, áudio original) + thumb_perdao.py
- orcamento-2027-votacao-feed-v1: orc.py (selfie no plenário após a votação do orçamento)
- convite-vila-marieta-novena-horizontal-v1: vm.py (horizontal, legenda simples embaixo + destaques)
- vm2.py — Domingo dos Herdeiros de Deus (Vila Marieta), stories 60 s, câmera lenta + transições de luz, sem trilha
- virada.py — Virada Solidária São Mateus, stories da chegada e arrumação das cadeiras (som ambiente, sem trilha)
- virada_feed.py + projeto_virada.json — Virada Solidária São Mateus, feed 75 s (fala do Bispo + líder comunitário, flash de abertura, 42 coberturas)
- amizade.py — Encontro da Amizade FJU + FTU, stories 53 s 'juntos e misturados' (som ambiente contínuo do evento)
- saude.py + projeto_saude.json — Encontro do Grupo da Saúde Universal, stories 49 s (fala contínua + 21 coberturas)
- Saúde v2: trilha 'Sacrifício (Instrumental)' enviada pelo cliente, mixada a -30 LUFS sob a fala (-15)
- amizade_pov.py — Encontro da Amizade, vlog POV para feed (áudio original por trecho)
- projeto_motiv.json — mensagem de segunda-feira (IMG_5551), legendas acima da cabeça
- Saúde feed v3: v1 + trilha a -10 dB (era -14 dB no v2); legenda em edicao/encontro-grupo-da-saude-legenda.txt
- thumb_saude.py — capa do Encontro do Grupo da Saúde (foto do grupo enviada pelo Daniel)
- saude_feed.py + projeto_saude2.json — Saúde feed v4: fala + final com aplausos (6013) e foto do grupo (6012); trilha a -10 dB
- vm3.py — Herdeiros de Deus (Vila Marieta) feed cinemático: trechos do áudio do culto + legendas + 28 planos em câmera lenta
- boasfestas.py + projeto_bf.json — Boas Festas vertical: IMG_5548 (sem a largada falsa) + emenda IMG_5550, legendas na cintura, trilha de piano a -27 LUFS
- Boas Festas v3: segundo celular (IMG_4538–4543) como segundo ângulo, sincronizado por correlação de áudio com a tomada principal
- convite_2712.py + projeto_conv2712.json — convite do último domingo do ano (27/12, Templo de Salomão), legendas acima da cabeça
- vm3_semtitulo.py — Herdeiros de Deus feed v2: igual ao vm3.py, sem o título de abertura
- vm4.py — Herdeiros de Deus feed v3: sem título, sem as imagens do pão e sem a frase da Fogueira Santa
- permanecer.py — "Permanecer" v1: montagem aleatória e rápida (um corte por batida), trilha "Sacrifício" no 2º refrão, título em 2 linhas no topo
- permanecer2.py + estab.py — "Permanecer" v2 (1 min): trechos mais firmes de cada clipe, planos de 2-3 batidas, câmera lenta leve, transição de luz em alguns cortes, sem a Copa
- permanecer3.py + rostos.py + enquadra.py (+ permanecer3_planos.json / permanecer3_enq.json) — "Permanecer" v3: título na altura do peito (YB=1220), enquadramento de cada plano por detecção de rosto (mediapipe), sem fotos no meio, trechos da entrega de presentes com o rosto dele visível
- permanecer4.py (+ permanecer4_planos/enq/grupos.json, estab2.py) — "Permanecer" v4: 52 planos, cada clipe usado uma única vez, 12 eventos (igreja, presentes, FJU/dominó, Encontro da Amizade, Virada Solidária, Saúde, esposa no Templo, Natal Solidário, Itaim Paulista, Telecentro, Iasme, CPI); sem Copa
- permanecer5.py (+ permanecer5_planos/enq/grupos.json) — "Permanecer" v5: sem Natal Solidário, Telecentro e dominó; 43 planos, cada clipe uma vez

# Virada da Honra (mensagem de 31/12 no Templo de Salomão)
- virada_honra.py + projeto_viradahonra.json — selfie corrida sem os 8,7 s iniciais sem fala; legendas no alto (cy 330), acima da cabeça e da placa; topo escurecido em degradê (n2/grad.png) para contraste; título nos 3 s iniciais → edicao/virada-da-honra-convite-v1(.mp4/-celular)
