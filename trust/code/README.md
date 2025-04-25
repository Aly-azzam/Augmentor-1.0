# Foundation Models for Universal Image Segmentation

This repository contains the materials for the thesis on transferability of foundation models for segmentation tasks across diverse domains.

## Repository Structure

```
TRUST/
├── code/                # Code implementations and demos
│   └── feature_visualization.py  # Script for visualizing feature spaces
├── figures/             # Figures and visualizations
├── README.md            # This file
├── references.bib       # BibTeX references
└── report.tex           # Main LaTeX document
```

## Compiling the LaTeX Document

To compile the LaTeX document:

1. Ensure you have a LaTeX distribution installed (e.g., TeXLive, MiKTeX).
2. Run the following commands:

```bash
cd TRUST
pdflatex report.tex
bibtex report
pdflatex report.tex
pdflatex report.tex
```

The multiple `pdflatex` runs are necessary for proper cross-references and bibliography.

## Feature Visualization Tool

The repository includes a Python script for visualizing feature spaces of foundation models:

```bash
cd TRUST/code
python feature_visualization.py --model clip --images path/to/image1.jpg path/to/image2.jpg
```

Supported models:
- `clip`: OpenAI's CLIP model
- `sam`: Meta AI's Segment Anything Model
- `mae`: Meta's Masked Autoencoder

## Dependencies

### LaTeX
- amsmath
- amssymb
- graphicx
- hyperref
- geometry
- enumitem
- longtable

### Python
- numpy
- matplotlib
- torch
- torchvision
- pillow
- umap-learn
- segment_anything (for SAM)
- clip (for CLIP)

## Citation

If you use this work in your research, please cite:

```bibtex
@thesis{eldrissi2025foundation,
  title={Foundation Models for Universal Image Segmentation},
  author={El Idrissi Dafali, Rayan},
  school={Your University},
  year={2025}
}
``` 