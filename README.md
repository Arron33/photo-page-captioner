# Photo page captioner

Generates a title for a photobook page of 1-3 photos, e.g. "Beach day at Bondi, 8th March 2018".

- **baseline**: Rekognition labels -> keyword rules -> event; date and place from EXIF -> template.
- **vlm** (main): date and place from EXIF in code; a small local vision-language model
  (Qwen3-VL-2B-Instruct) writes only the activity phrase; guard-rails strip invented dates.

```python
from captioner.pipeline import generate_caption
generate_caption(["/data/skiing-holiday/Image_1.jpg", "/data/skiing-holiday/Image_10.jpg"])  # method="vlm" or "baseline"
```

## Setup (once)
0. Clone the dataset repo next to this folder (`../interview.data-science.titles-from-photo-content`), or set `DATA=/path/to/data`.
1. Docker Desktop -> Settings -> Resources: at least 12 GB memory.
2. Download the models into `./models/hf` (the containers run offline):
   ```bash
   python3 -m pip install "huggingface_hub[cli]"
   export HF_HOME="$(pwd)/models/hf"
   hf download Qwen/Qwen3-VL-2B-Instruct                                     # ~4.3 GB, captioner
   hf download laion/CLIP-ViT-B-32-laion2B-s34B-b79K --include "open_clip_*"  # ~1.2 GB, evaluation only
   ```
3. `./run.sh build`

## Run
```bash
./run.sh caption /data/day-at-beach/Image_1.jpg --json   # one page
./run.sh all            # EDA -> dev pages -> captions -> eval -> held-out test pages -> captions -> eval -> rating sheet
SPLIT=test ./run.sh eval                                 # any step on the held-out test set
SPLIT=test ./run.sh human score                          # after filling outputs/test/human/ratings.csv
```
Outputs: `outputs/eda/report.md`; dev set (prompt v1 ablation) in `outputs/`; **headline results in `outputs/test/`**.
`./run.sh human` (and `all`) regenerates `ratings.csv`, so back up filled-in ratings first. Full write-up: `WRITEUP.md`.

## Layout
- `src/captioner/`: `data` (EXIF, Rekognition, image loading), `geo` (offline reverse geocoding), `facts` (date and
  place phrases), `baseline`, `vlm`, `clip_model` (evaluation only), `pipeline` (`generate_caption`).
- `scripts/`: `eda`, `make_pages`, `run_captions`, `evaluate`, `loao_baseline`, `human_eval`, `caption`.
