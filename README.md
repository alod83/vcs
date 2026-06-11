# Supplementary Website

This folder contains a static multi-page website for the supplementary material.

## Contents

- `index.html`: home page
- `facts.html`: data facts section
- `stories.html`: generated stories section
- `metrics.html`: metrics section
- `code.html`: code section
- `code/`: copied notebooks for direct download/opening from the website
- `csv/`: copied datasets for direct download/opening from the website
- `styles.css`: visual design
- `app.js`: client-side rendering for the individual pages
- `data/site-data.json`: generated data snapshot
- `data/site-data.js`: browser-ready embedded data so the site also works when opened directly from the filesystem
- `build_data.py`: script that rebuilds `site-data.json` from the project CSV files and notebooks

## Rebuild the website data

From the project root:

```bash
python3 website/build_data.py
```

## Open the website

Open `website/index.html` in a browser, then move across sections with the menu.
