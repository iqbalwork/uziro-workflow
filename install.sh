#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="$REPO_DIR/skills/uziro-workflow"

MODE="global"
PROJECT_DIR=""
WITH_VENV=0
INSTALL_CLAUDE=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [OPTIONS]

Install skill uziro-workflow ke Antigravity / Claude Code atau ke workspace tertentu.

Options:
  --global            Symlink ke ~/.gemini/config/skills/uziro-workflow (default)
  --project <dir>     Symlink ke <dir>/.agents/skills/uziro-workflow
  --claude            Sekalian symlink ke ~/.claude/skills/uziro-workflow (untuk mode --global)
  --with-venv         Buat Python venv di repo ini (.venv) & install requirements.txt
  -h, --help          Tampilkan bantuan ini
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --global)
      MODE="global"
      shift
      ;;
    --project)
      if [[ $# -lt 2 ]]; then
        echo "Error: --project butuh argumen path direktori." >&2
        exit 1
      fi
      MODE="project"
      PROJECT_DIR="$2"
      shift 2
      ;;
    --claude)
      INSTALL_CLAUDE=1
      shift
      ;;
    --with-venv)
      WITH_VENV=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: opsi tidak dikenal: $1" >&2
      usage
      exit 1
      ;;
  esac
done

if [[ ! -d "$SKILL_SRC" ]]; then
  echo "Error: direktori skill tidak ditemukan di $SKILL_SRC" >&2
  exit 1
fi

link_skill() {
  local dest="$1"
  local dest_parent
  dest_parent="$(dirname "$dest")"
  mkdir -p "$dest_parent"

  if [[ -L "$dest" ]]; then
    rm "$dest"
  elif [[ -e "$dest" ]]; then
    echo "Error: tujuan sudah ada dan bukan symlink: $dest" >&2
    echo "Hapus atau pindahkan manual terlebih dahulu jika ingin menimpa." >&2
    exit 1
  fi

  ln -s "$SKILL_SRC" "$dest"
  echo "Symlink terpasang: $dest -> $SKILL_SRC"
}

if [[ "$MODE" == "global" ]]; then
  link_skill "${HOME}/.gemini/config/skills/uziro-workflow"
  if [[ "$INSTALL_CLAUDE" -eq 1 || -d "${HOME}/.claude/skills" ]]; then
    link_skill "${HOME}/.claude/skills/uziro-workflow"
  fi
else
  if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "Error: folder project tidak ditemukan: $PROJECT_DIR" >&2
    exit 1
  fi
  ABS_PROJECT="$(cd "$PROJECT_DIR" && pwd)"
  link_skill "${ABS_PROJECT}/.agents/skills/uziro-workflow"
fi

if [[ "$WITH_VENV" -eq 1 ]]; then
  echo "Menyiapkan Python venv di $REPO_DIR/.venv ..."
  if command -v uv >/dev/null 2>&1; then
    uv venv "$REPO_DIR/.venv"
    uv pip install --python "$REPO_DIR/.venv/bin/python" -r "$REPO_DIR/requirements.txt"
  elif command -v python3 >/dev/null 2>&1; then
    python3 -m venv "$REPO_DIR/.venv"
    "$REPO_DIR/.venv/bin/pip" install --upgrade pip
    "$REPO_DIR/.venv/bin/pip" install -r "$REPO_DIR/requirements.txt"
  else
    echo "Error: python3 tidak ditemukan di PATH." >&2
    exit 1
  fi
  echo "Python venv siap: $REPO_DIR/.venv/bin/python"
fi

echo ""
echo "Pengecekan dependency sistem:"
missing=0
for bin in ffmpeg ffprobe python3; do
  if command -v "$bin" >/dev/null 2>&1; then
    echo "  [OK] $bin ($(command -v "$bin"))"
  else
    echo "  [MISSING] $bin"
    missing=1
  fi
done

if [[ "$missing" -eq 1 ]]; then
  echo ""
  echo "Beberapa binary belum ada. Cara install cepat:"
  echo "  macOS (Homebrew) : brew install ffmpeg python"
  echo "  Ubuntu / Debian  : sudo apt update && sudo apt install -y ffmpeg python3 python3-venv"
  echo "  Arch Linux       : sudo pacman -S ffmpeg python"
fi

echo ""
echo "Opsional: salin isi $REPO_DIR/rules/grill-me.md ke AGENTS.md / GEMINI.md / CLAUDE.md agar aturan /grill-me selalu aktif."
