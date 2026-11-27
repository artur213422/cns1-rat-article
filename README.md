# Loss of an Aire enhancer in rats drives progressive interferon-mediated skin disease despite anti-interferon autoantibodies
This repository contains the analysis code used to process data and generate figure panels for the manuscript:

**Loss of an Aire enhancer in rats drives progressive interferon-mediated skin disease despite anti-interferon autoantibodies**

The analyses were performed in Jupyter notebooks using Python, primarily with Polars for data processing and Matplotlib for figure generation. 
Figure panels were exported mainly as SVG files to allow vector-based post-processing.

This repository is provided as a research-code archive to document the analysis workflow. 
It is not intended as a polished or fully portable software package. 
Some notebooks may require local path adjustments or additional setup to run from start to finish. 
However, the repository reflects the code used to generate the analyses and figure panels reported in the manuscript.

## Repository structure

```text
article/
├── data/              # Data used for analyses and figure generation
├── notebooks/         # Analysis notebooks
│   └── panels/        # Entry-point notebooks/scripts for generating individual figure panels
├── output/            # Generated figure panels; not included in this repository
└── protocols/         # Project configuration files
```

The main entry points for figure generation are located in `article/notebooks/panels/`. 

Large generated output files are not included in the repository, as the final figure panels are available in the article.

