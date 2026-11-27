---
name: editor-sansao-pereira
description: Edita vídeos verticais (Reels 1080x1920) do Vereador Sansão Pereira no padrão visual aprovado em novembro de 2026 — legenda centralizada em Instrument Sans com palavras-título grandes em branco e verde-limão, entrada desfocada das palavras, cortes de zoom com clarão, cobertura com imagens de apoio, fotos em placa, título-gancho no primeiro quadro, abertura com foco/óculos e som tratado. Use SEMPRE que pedirem para editar, legendar, cortar ou "colocar texto" em um vídeo do Sansão — fala para a câmera, mensagem bíblica ou motivacional, corte de pregação, debate na Câmara, ação do mandato com imagens de apoio — e também para capa/thumb e legenda de postagem desses vídeos, mesmo que não citem a skill. Tem prioridade sobre reels-ideologico-sp e edicao-reels-denuncia-dcs, cujos visuais (Barlow em caixa alta, pílulas e ícones) foram substituídos por este.
---

# Editor Sansão Pereira

Padrão único de edição dos vídeos do mandato, tirado de uma sequência de vídeos aprovados pelo responsável pela comunicação (motivacional, pregação, debate, Olhar Solidário). O motor `scripts/editor.py` já faz o visual; o seu trabalho é entender o material, tomar as decisões editoriais e escrever o `projeto.json`.

O que foi reprovado no caminho, e por quê, está em `references/aprendizados.md`. Leia antes do primeiro vídeo: evita repetir seis versões.

## Antes de começar

Você não ouve o som nem vê o movimento. Tudo é conferido por quadros, medições e retranscrição; diga isso na entrega e peça para quem pediu assistir.

A pasta de trabalho no scratchpad some entre sessões, então rode o preparo sempre:

```bash
SK=~/.claude/skills/editor-sansao-pereira; WORK=<scratchpad>/edicao
bash "$SK/scripts/setup.sh" "$WORK"; export PATH="$WORK/bin:$PATH"; PY="$WORK/venv/bin/python"; cd "$WORK"
```

## Processo

1. **Veja o material inteiro.** `ffprobe`, uma folha de quadros e a transcrição de cada arquivo com fala:
   ```bash
   "$PY" "$SK/scripts/transcribe.py" "$WORK" "Vereador Sansão Pereira. <nomes e termos do vídeo>" video.mp4
   ```
   Ela imprime as palavras numeradas; esses números são a base do projeto. Se houver roteiro, compare: ele costuma improvisar. Se a pasta só tiver imagens de apoio, o vídeo principal provavelmente não chegou — pergunte antes de montar sem fala.
2. **Decida o corte.** Tire silêncios longos, tropeços, repetições e o que foi pedido para sair. Em pregação e debate, comece por uma frase que se entende sozinha. Depois de cortar, retranscreva o áudio montado para ver se nenhuma palavra foi comida.
3. **Escreva o `projeto.json`** (formato e exemplos em `references/projeto.md`; um projeto real em `assets/exemplos/`).
4. **Confira os tempos e mostre quadros antes do render completo:**
   ```bash
   "$PY" "$SK/scripts/editor.py" projeto.json check
   "$PY" "$SK/scripts/editor.py" projeto.json frames 0.0,4.5,12.0,30.0 test/q.jpg
   ```
   `check` marca frases curtas (`<-- curto`); resolva juntando frases em `ends`. Olhe os quadros: leitura sobre a roupa, texto sobre rosto e quebras estranhas só se pegam vendo.
5. **Som e render**, em segundo plano (cerca de 7 s de máquina por segundo de vídeo):
   ```bash
   "$PY" "$SK/scripts/editor.py" projeto.json audio
   "$PY" "$SK/scripts/editor.py" projeto.json render "<pasta do bruto>/edicao/nome-v1.mp4"
   ```
   Sai também `nome-v1-celular.mp4` (abaixo de 30 MB), que é o que se envia com SendUserFile. Extraia quadros do arquivo final e confira.
6. **Entregue** em uma pasta `edicao/` ao lado do bruto, com versão no nome, sem sobrescrever. Liste o que foi decidido por você, o que precisa de conferência (palavras duvidosas, números, nomes) e não publique nada.

Cada pedido de ajuste vira uma versão nova (`-v2`, `-v3`): mude só o projeto e renderize de novo.

## Padrão visual

O motor aplica isto sozinho; saiba o que é para escolher bem as classes e explicar a quem pediu.

- **Fonte:** Instrument Sans, peso 700, minúsculas (maiúscula só em nomes, Deus, Palavra), letras juntas. Sem pontuação final, exceto interrogação.
- **Cores:** branco e verde-limão `#C8F20A` nos destaques. Sobre fundo quente ou verde o limão some: troque aquele destaque para branco (`"b"`).
- **Tudo centralizado.** Frase pequena de apoio em cima, palavra-título grande embaixo; título de duas palavras longas empilha em duas linhas e forma a frase de efeito ("pede / perdão").
- **Classes de linha:** `s` pequena · `m` média · `t` título branco · `b` título branco grande · `o` destaque verde grande · `g` destaque verde médio · `v` versículo em serifada itálica · `r` referência bíblica · `x` crédito.
- **Sombra:** só um halo difuso. Sombra marcada foi reprovada.
- **Animação:** cada palavra entra desfocada e sobe até focar, no tempo em que é falada.
- **Tempo de leitura:** nenhuma palavra menos de ~0,75 s na tela; frase com destaque fica até 1,25 s depois da última palavra.
- **Posição:** quando quem fala está em quadro, texto na altura do peito, sem cobrir o rosto; sobre imagem de apoio, mais embaixo. Use `zones` quando os planos mudam.
- **Cor da imagem:** leve e natural (contraste suave, um pouco de calor, vinheta fraca). Grade escura foi reprovada.
- **Cortes:** alternar zoom aberto e fechado nas viradas de frase (`shots`), com estouro leve de luz; `flash` (clarão) só nos 3 ou 4 pontos fortes.
- **Som:** voz em -14 LUFS, chiado curto nos cortes e batida nos clarões. Sem trilha sintetizada (reprovada): use `audio.music` só com arquivo que for enviado; se não houver, entregue sem música e sugira o perfil de trilha.

## Recursos por tipo de vídeo

- **Fala para a câmera / motivacional:** cortes de zoom, destaques, versículo em `v` com a referência em `r` (se ele não disser a referência, identifique pelo texto e avise).
- **Corte já editado (pregação com cobertura pronta):** `"look": false` — só o texto entra; imagem e áudio ficam como estão.
- **Pregação bruta com imagens de apoio:** `broll` da plateia sobre os trechos tremidos e sobre os cortes de pausa. Áudio de ambiente com eco: `"audio": {"isolate": 0.9}`.
- **Debate / resposta:** título-gancho já no primeiro quadro (`titles` com `"ready": true, "dark": true`), `photos` em placa enquanto ele cita os programas. O gancho é o que for pedido; se o título não for o que a pessoa disse literalmente, avise e ofereça a versão colada na fala.
- **Ação do mandato (entrega, mutirão):** fala dele como base, `broll` dos clipes de apoio, depoimentos inteiros com legenda, crédito das entidades em `x` no fim. Abertura criativa quando o tema permitir: `focus` desfoca e foca no ritmo da fala, e `glasses_from` traz os óculos até a câmera.
- **Capa:** `scripts/capa.py foto.jpg capa.jpg "linha verde" "linha branca" [centro_x]`. A preferência é o vereador na capa com uma pergunta.

## Cuidados editoriais

- **Use as palavras que ele fala.** Corrija só o que a transcrição ouviu errado, e liste essas correções na entrega ("ônibus" por "onde", "CadÚnico", número de lei).
- **Números e leis:** confira com a memória do projeto e o site antes de escrever na tela. A lei da telemedicina é a 17.718. Não atribua à lei do vereador resultados que são da Prefeitura.
- **Crédito de parceiros:** quando o roteiro pedir, o crédito aparece no vídeo e na legenda.
- **Imagem de terceiros:** evite clipes com crianças; lembre do termo de autorização quando houver beneficiários em primeiro plano.
- **Legenda de postagem:** na voz do vereador, sempre no plural ("nós", "nosso mandato"), com o crédito das parcerias e sem número contestável.

## Arquivos

- `scripts/setup.sh` — ambiente (venv, ffmpeg assinado, isolador de voz).
- `scripts/transcribe.py` — transcrição com palavras numeradas.
- `scripts/editor.py` — motor: `check`, `frames`, `audio`, `render`.
- `scripts/capa.py` — capa 1080x1920.
- `references/projeto.md` — formato do projeto.json, campo a campo.
- `references/aprendizados.md` — o que foi aprovado e reprovado, com o motivo.
- `assets/exemplos/` — projetos reais (Olhar Solidário).
