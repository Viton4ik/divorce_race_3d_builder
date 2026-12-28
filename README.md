# Divorce counts | 1948 - September 2026

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![Video](https://img.shields.io/badge/Video-1080x1920%20%7C%2030fps-green) ![Length](https://img.shields.io/badge/Length-72s-lightgrey)

English edition

| 1980 | September 2026 |
| :---: | :---: |
| ![1980](previews/preview_1980.png) | ![2026](previews/preview_2026.png) |

## English

A 72-second vertical MP4 with original procedural stereo music, shaded gray-to-green 3D bars, smooth rank transitions, and English on-screen labels. The project contains the rendered MP4 separately and a reproducible generator.

Run `python run.py`. The bootstrap creates a temporary virtual environment, installs dependencies, renders the video, and removes temporary assets and the environment. Internet is needed for dependency installation, not for the bundled dataset. With dependencies already installed, use `python run.py --worker`; `--preview` generates four preview PNGs. FFmpeg is discovered on PATH or through imageio-ffmpeg. The renderer uses Pillow for efficient raster rendering; the bootstrap follows the supplied skill template. Fonts are bundled for reproducible text rendering.

### Read the chart correctly

- **This is a selected sample of 18 countries, not a complete world ranking.** The visible top 12 ranks are computed within the sample.
- Counts describe divorces in one year, not percentages, probabilities, divorced people, or a cumulative total.
- The clock reaches September 2026. **There are no invented 2026 annual totals or September 2026 counts.** After a country's last observation, its bar holds the last published value and is marked with its observation year and `archive`.
- Between observations, the animation interpolates values and marks them `~`. These intermediate values are visualization estimates, not measured monthly or annual observations. Long gaps (over three years) hold the last observation and use a short eased transition into the next observation, also marked ~. The US 2000 and China 2024 coverage changes use this same treatment. Rank positions are smoothed with a 35-frame Hann window.
- A country enters the graphic when its first observation in this dataset becomes available. Entry does not mean that divorce began or was legalized that year. Missing data are not zero divorces.
- Source coverage changes matter. Early US figures are national estimates including annulments. The UN/CDC US series since 2000 covers reporting states rather than all US states. China UN observations and the 2024 MCA total have different coverage (the MCA total includes court divorces). These breaks must not be interpreted as social trend alone.
- Russia before 1991 refers to the Russian republic series, not the whole USSR. Germany begins in 1991 here; West and East Germany are not combined. Current flags identify series and are not historical flags.
- Definitions, registration systems, territory, completeness, source precision, and revisions vary across countries. Consult the source footnotes before using values for analysis.
- These are sources retrieved on 4 November 2026. The time axis ends in September 2026; this is not an archived reconstruction of exactly what was public on that date.

### Data and provenance

`data/observations.csv` contains the published input observations and reliability fields. `data/series.json` is the rendering dataset. `data/labels_en.json` contains the English interface text. `SOURCES.md` links the sources and records coverage limitations. The animation's interpolated frame values are not added to the observations CSV.

The main source is United Nations Statistics Division, Demographic Statistics Database, POP table 16, total urban/rural residence. Two country-page sets cover early and recent years; occurrences are preferred over registrations when both exist. Supplemental sources: CDC/NCHS historical national estimates and provisional 2024 counts, Rosstat provisional 2023-2024 totals, and the Ministry of Civil Affairs 2024 total reported by China News Service.

