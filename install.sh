#!/bin/bash
# VideoAutoMaker v3 — Install Script
# Copies agents and skills to ~/.claude/ for use with Claude Code

set -e

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="$HOME/.claude"
AGENTS_DIR="$CLAUDE_DIR/agents"
SKILLS_DIR="$CLAUDE_DIR/skills"

echo "=== VideoAutoMaker v3 Installation ==="
echo "Source: $REPO_DIR"
echo "Target: $CLAUDE_DIR"
echo ""

# Create target directories
mkdir -p "$AGENTS_DIR" "$SKILLS_DIR"

# Install agents
echo "[1/3] Installing agents..."
for agent in "$REPO_DIR/agents/"*.md; do
    name=$(basename "$agent")
    cp "$agent" "$AGENTS_DIR/$name"
    echo "  ✓ $name"
done

# Install skills
echo "[2/3] Installing skills..."
for skill_dir in "$REPO_DIR/skills/"*/; do
    skill_name=$(basename "$skill_dir")
    mkdir -p "$SKILLS_DIR/$skill_name"
    cp -r "$skill_dir"* "$SKILLS_DIR/$skill_name/"
    echo "  ✓ $skill_name"
done

# Setup .env
echo "[3/3] Setting up environment..."
if [ ! -f "$REPO_DIR/.env" ]; then
    cp "$REPO_DIR/.env.example" "$REPO_DIR/.env"
    echo "  ✓ .env created from .env.example"
    echo "  ⚠️  Please edit .env and add your API keys"
else
    echo "  ✓ .env already exists"
fi

echo ""
echo "=== Installation Complete ==="
echo ""
echo "Next steps:"
echo "1. Edit .env with your API keys:"
echo "   nano $REPO_DIR/.env"
echo ""
echo "2. Place your Korean script at:"
echo "   VideoAutoMaker/user_input/script/script.md"
echo "   (Create the directory if it doesn't exist)"
echo ""
echo "3. In Claude Code, type:"
echo "   VideoAutoMaker3 실행"
echo ""
echo "Required API keys:"
echo "  CLOVA_API_KEY / CLOVA_API_KEY_ID  (TTS - default)"
echo "  PIXABAY_API_KEY                    (media search)"
echo "  GEMINI_API_KEY                     (media generation)"
echo "  FREESOUND_API_KEY                  (BGM/SFX)"
echo ""
echo "Optional:"
echo "  ELEVENLABS_API_KEY / ELEVENLABS_VOICE_ID  (alternative TTS)"
