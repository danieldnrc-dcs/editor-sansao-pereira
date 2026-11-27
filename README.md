# editor-sansao-pereira

Skill para o [Claude Code](https://claude.com/claude-code) que edita vídeos verticais (Reels 1080x1920) no padrão dos vídeos do Vereador Sansão Pereira: legenda centralizada em Instrument Sans, palavras-título grandes em branco e verde-limão, cortes de zoom com clarão, cobertura com imagens de apoio, fotos em placa, título-gancho, abertura com foco/óculos e som tratado.

## Instalar

```bash
git clone https://github.com/danieldnrc-dcs/editor-sansao-pereira ~/.claude/skills/editor-sansao-pereira
```

Abra uma sessão nova do Claude Code e peça, por exemplo: "edite este vídeo do Sansão: /caminho/do/video.mp4".

## Requisitos

- macOS com Apple Silicon (a transcrição usa `mlx-whisper`; o isolador de voz usa um efeito de áudio da Apple e é opcional).
- Python 3 e Node (o preparo baixa ffmpeg e ffprobe se não houver).

## O que tem aqui

- `SKILL.md` — processo e padrão visual.
- `scripts/editor.py` — motor de edição, dirigido por um `projeto.json`.
- `scripts/transcribe.py`, `scripts/setup.sh`, `scripts/capa.py`, `scripts/iso.swift`.
- `references/` — formato do projeto e o histórico do que foi aprovado e reprovado.
- `assets/exemplos/` — um projeto real como modelo (os caminhos de vídeo são ilustrativos).

## Fontes

Instrument Sans e Instrument Serif (projeto Instrument), distribuídas sob a SIL Open Font License 1.1.
