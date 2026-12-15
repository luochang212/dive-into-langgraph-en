#!/bin/bash
# Convert Jupyter notebooks to markdown format

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"
SKILL_DIR="$SCRIPT_DIR/skills/dive-into-langgraph"
REFERENCES="$SKILL_DIR/references"
OUTPUT_DIR=$(mktemp -d)
trap 'rm -rf "$OUTPUT_DIR"' EXIT

CHECK=0
if [ "${1:-}" = "--check" ]; then
    CHECK=1
    shift
    if [ "$#" -gt 0 ]; then
        echo "--check compares the full Skill" >&2
        exit 2
    fi
fi

# Skill navigation defines the published subset of the book.
NOTEBOOKS=("$@")
if [ "$#" -eq 0 ]; then
    NOTEBOOKS=()
    while IFS= read -r nb; do
        NOTEBOOKS+=("$nb")
    done < <(sed -nE 's|.*\(references/([0-9]+\.[a-z_]+)\.md\).*|\1.ipynb|p' "$SKILL_DIR/SKILL.md")
    if [ "${#NOTEBOOKS[@]}" -eq 0 ]; then
        echo "No reference links in SKILL.md" >&2
        exit 1
    fi
fi

# Convert a single notebook and rewrite its image references
convert_notebook() {
    local nb_path="$1"
    local filename
    filename=$(basename "$nb_path" .ipynb)
    local output_file="$OUTPUT_DIR/${filename}.md"

    echo "converting: $(basename "$nb_path") -> ${filename}.md"

    # Convert with the default exporter first (it creates a *_files folder)
    if uv run --locked jupyter nbconvert \
        --to markdown \
        --output-dir "$OUTPUT_DIR" \
        --output "${filename}.md" \
        "$nb_path" 2>&1; then
        echo "  ✅ done"
    else
        echo "  ❌ failed"
        return 1
    fi

    # Replace image references with comments (implemented in Bash)
    test -s "$output_file"
    # Match the ![alt](xxx_files/image.png) form and replace it with <!-- IMAGE: xxx/image.png -->
    perl -pi -e 's/!\[[^]]*\]\((.+?)_files\/([^)]+)\)/<!-- IMAGE: $1\/$2 -->/g' "$output_file"
    # Only trim trailing whitespace and EOF; never reformat code blocks that are
    # no longer bound to a notebook cell
    perl -0777 -pi -e 's/[ \t]+$//mg; s/\n+\z/\n/' "$output_file"
}

for nb in "${NOTEBOOKS[@]}"; do
    if [ ! -f "$nb" ]; then
        echo "Missing notebook: $nb" >&2
        exit 1
    fi
    convert_notebook "$nb"
done

# Only publish Markdown. nbconvert image directories stay in the temporary directory.
mkdir "$OUTPUT_DIR/references"
mv "$OUTPUT_DIR"/*.md "$OUTPUT_DIR/references/"
if [ "$CHECK" -eq 1 ]; then
    diff -qr "$REFERENCES" "$OUTPUT_DIR/references"
else
    mkdir -p "$REFERENCES"
    cp "$OUTPUT_DIR/references/"*.md "$REFERENCES/"
fi
