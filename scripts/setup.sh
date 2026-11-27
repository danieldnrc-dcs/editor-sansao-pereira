#!/bin/bash
# Prepara a pasta de trabalho: venv de Python, ffmpeg/ffprobe assinados e o isolador de voz.
# Uso: bash setup.sh <WORK>     (WORK = pasta nova no scratchpad; ela some entre sessões, então rode de novo)
set -e
SK="$(cd "$(dirname "$0")/.." && pwd)"; WORK="$1"; mkdir -p "$WORK/bin" "$WORK/audio" "$WORK/test"
[ -x "$WORK/venv/bin/python" ] || python3 -m venv "$WORK/venv"
"$WORK/venv/bin/pip" install -q mlx-whisper "opencv-python-headless<5" numpy pillow imageio-ffmpeg 2>&1 | grep -v notice || true
FF=$(command -v ffmpeg || true); [ -z "$FF" ] && FF=$("$WORK/venv/bin/python" -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
FP=$(command -v ffprobe || true)
if [ -z "$FP" ]; then TMP=$(mktemp -d); (cd "$TMP" && npm pack --silent @ffprobe-installer/darwin-arm64 >/dev/null && tar xzf ./*.tgz); FP="$TMP/package/ffprobe"; chmod +x "$FP" 2>/dev/null || true; fi
[ -x "$FF" ] || { echo "ffmpeg não encontrado"; exit 1; }; [ -x "$FP" ] || { echo "ffprobe não encontrado"; exit 1; }
[ "$FF" -ef "$WORK/bin/ffmpeg" ] || cp -L "$FF" "$WORK/bin/ffmpeg"; [ "$FP" -ef "$WORK/bin/ffprobe" ] || cp -L "$FP" "$WORK/bin/ffprobe"; chmod +x "$WORK/bin/"*
# binário sem assinatura morre com SIGKILL de vez em quando no macOS
xattr -c "$WORK/bin/ffmpeg" "$WORK/bin/ffprobe" 2>/dev/null || true; codesign --force -s - "$WORK/bin/ffmpeg" "$WORK/bin/ffprobe" 2>/dev/null || true
# isolador de voz da Apple (tira reverb e ruído); opcional
[ -x "$WORK/bin/iso" ] || swiftc -O "$SK/scripts/iso.swift" -o "$WORK/bin/iso" 2>/dev/null || echo "aviso: isolador de voz não compilou (sem swiftc); audio.isolate ficará indisponível"
echo "pronto. export PATH=\"$WORK/bin:\$PATH\"; PY=\"$WORK/venv/bin/python\""
