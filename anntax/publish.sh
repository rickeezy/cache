#!/bin/bash
# BLCI-A GitHub Release & Archive Script
# Steps 9-10: Prepare for GitHub, Zenodo, and OSF publication

set -e

echo "=== BLCI-A Publication Preparation ==="
echo ""

# -------------------------------------------------------------------
# STEP 9: GitHub Release preparation
# -------------------------------------------------------------------

echo "--- Step 9: Preparing GitHub release ---"

# 1. Initialize git if needed
if [ ! -d ".git" ]; then
  git init
  echo "Git repo initialized."
fi

# 2. Create .gitignore
cat > .gitignore << 'EOF'
__pycache__/
*.pyc
*.pyo
.pytest_cache/
blci_a.db
*.db-journal
.env
.DS_Store
*.egg-info/
dist/
build/
EOF
echo ".gitignore created."

# 3. Stage all files
git add .
git status

# 4. Instructions for pushing (don't push automatically — user must set remote)
echo ""
echo "To publish to GitHub:"
echo "  git commit -m 'BLCI-A v1.0.0 — initial release'"
echo "  git remote add origin https://github.com/YOUR_USERNAME/blci-a.git"
echo "  git branch -M main"
echo "  git push -u origin main"
echo ""
echo "Then create a GitHub release:"
echo "  - Go to: https://github.com/YOUR_USERNAME/blci-a/releases/new"
echo "  - Tag: v1.0.0"
echo "  - Title: BLCI-A v1.0.0 — Black Linguistic & Cultural Influence Taxonomy for Anime"
echo "  - Attach: data/*.csv, taxonomy/categories.json, docs/*.md"
echo ""

# -------------------------------------------------------------------
# STEP 10: Zenodo / OSF Archive preparation
# -------------------------------------------------------------------

echo "--- Step 10: Preparing archive bundle for Zenodo/OSF ---"

ARCHIVE_DIR="blci-a-v1.0.0"
mkdir -p "$ARCHIVE_DIR"

# Copy publication-ready files
cp README.md "$ARCHIVE_DIR/"
cp -r taxonomy "$ARCHIVE_DIR/"
cp -r data "$ARCHIVE_DIR/"
cp -r docs "$ARCHIVE_DIR/"
cp -r tests "$ARCHIVE_DIR/"
cp api/main.py "$ARCHIVE_DIR/"

# Create CITATION.cff (Zenodo / GitHub citation format)
cat > "$ARCHIVE_DIR/CITATION.cff" << 'EOF'
cff-version: 1.2.0
message: "If you use this framework, please cite it as below."
type: software
title: "BLCI-A: Black Linguistic and Cultural Influence Taxonomy for Anime"
version: 1.0.0
date-released: "2024-01-01"
abstract: >
  A structured classification framework for identifying and analyzing the
  presence of AAVE, Black discourse systems, Black musical tradition, and
  related cultural influences in anime and anime-adjacent animation.
keywords:
  - AAVE
  - African American Vernacular English
  - anime studies
  - Black cultural influence
  - sociolinguistics
  - media studies
  - Afrofuturism
  - computational humanities
license: CC-BY-4.0
repository-code: "https://github.com/YOUR_USERNAME/blci-a"
EOF

# Create zenodo.json metadata
cat > "$ARCHIVE_DIR/zenodo.json" << 'EOF'
{
  "title": "BLCI-A: Black Linguistic and Cultural Influence Taxonomy for Anime",
  "description": "A classification framework for language, discourse, and cultural encoding in animation. Includes taxonomy (10 categories), dataset schemas, sample data (19 titles), annotation guide, FastAPI backend, and whitepaper outline.",
  "upload_type": "dataset",
  "access_right": "open",
  "license": "cc-by",
  "keywords": [
    "AAVE", "African American Vernacular English", "anime", "Black cultural influence",
    "sociolinguistics", "media studies", "Afrofuturism", "classification framework"
  ],
  "version": "1.0.0",
  "language": "eng",
  "notes": "This dataset is preliminary and intended for research use. All classifications carry confidence scores. Uncertain attributions are explicitly flagged. Category X (False Positives) is a first-class diagnostic category."
}
EOF

# Create ZIP archive
zip -r "blci-a-v1.0.0.zip" "$ARCHIVE_DIR/" -x "*.pyc" -x "__pycache__/*"
echo "Archive created: blci-a-v1.0.0.zip"

echo ""
echo "To upload to Zenodo:"
echo "  1. Go to https://zenodo.org/deposit/new"
echo "  2. Upload: blci-a-v1.0.0.zip"
echo "  3. Fill metadata from zenodo.json"
echo "  4. Select: Dataset | Open Access | CC-BY 4.0"
echo "  5. Add keywords from zenodo.json"
echo "  6. Click Publish → receive DOI"
echo "  7. Update CITATION.cff and README.md with the DOI"
echo ""
echo "To upload to OSF:"
echo "  1. Go to https://osf.io"
echo "  2. Create new project: BLCI-A"
echo "  3. Upload blci-a-v1.0.0.zip to Files"
echo "  4. Add description from README.md abstract"
echo "  5. Add contributors (yourself + any collaborators)"
echo "  6. Make project public"
echo "  7. Generate OSF DOI via Add-ons"
echo ""
echo "=== Done ==="
