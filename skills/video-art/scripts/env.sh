# Source in a shell with the project folder as working directory. User-supplied paths win.
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
if [ -z "${PY:-}" ]; then
    for p in .pose-env/bin/python ../.pose-env/bin/python ../../.pose-env/bin/python ../../../.pose-env/bin/python; do
        if [ -x "$p" ]; then PY="$(cd "$(dirname "$p")" && pwd)/python"; break; fi
    done
fi
export PY="${PY:-python3}"
export NODE_PATH="${NODE_PATH:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules}"
"$PY" -c "import cv2,numpy"
node -e "require('@napi-rs/canvas');require('sharp')"
command -v ffmpeg >/dev/null
command -v ffprobe >/dev/null
