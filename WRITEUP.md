# Captioning photobook pages: write-up

**Task:** caption a page of 1-3 photos, e.g. "Beach day at Bondi, 8th March 2018".
**Deliverables:** code (scripts in Docker, see `README.md`), `generate_caption(image_paths) -> str` in `src/captioner/pipeline.py`, example outputs and evaluation results in `outputs/`, this write-up. Time spent: ~4 hours.

## Summary

- **Approach:** a hybrid. Code supplies the facts (date from EXIF, place from offline reverse geocoding); a small local vision-language model (VLM, Qwen3-VL-2B) looks at the photos and writes only the activity phrase. A rule-based baseline over the Rekognition labels is the comparison.
- **Privacy:** all models run locally in Docker with networking disabled.
- **Results (held-out photos):** the VLM wrote far fewer generic titles (0% by my list, ~7% counting near-generic ones like "Family fun"; baseline 30%), the one clearly significant difference. It also scored higher on CLIPScore (0.69 vs 0.65) and event accuracy (0.88 vs 0.70), but with only 4 albums those differences aren't statistically clear. No hallucinated dates or places, though the facts are only as true as the metadata. Cost: ~26 s per page on a laptop CPU vs ~0.04 s for the baseline. A full re-run on 8 Dec reproduced every caption and metric exactly (greedy decoding); only latency varies.

**Assumptions:** a page is already grouped by the customer or curation step; a vaguer true title beats a specific false one; missing EXIF degrades the caption (no date or place) rather than guessing; free local models only.

## 1. Exploration

313 photos in 4 albums (beach, garden party, skiing, grandkids). Every photo has an EXIF timestamp, GPS, and Rekognition labels (median 15 per photo; a third below 70% confidence). Full report: `outputs/eda/report.md`.

| Finding | Why it matters |
|---|---|
| Only 17% of beach photos have any beach-type label (party 45%, skiing 68%) | a labels-only system has a low ceiling, so the main approach must look at pixels |
| One GPS point per album (Bondi, Brockley, Yuzawa, Knutsford); the beach photos show Cape Town's Table Mountain | metadata is partly synthetic and can contradict the pixels |
| Party timestamps span 6 months, skiing a year | date phrasing must handle spread |
| Some photos are stored rotated (EXIF orientation) | images must be rotated before a model sees them |

**Useful features:** timestamp → date phrase; GPS → place name; labels → baseline and hints for the VLM; pixels → what's actually happening.

## 2. Ideation

| Approach | Pros | Cons | Verdict |
|---|---|---|---|
| Rules on labels + template | instant, explainable, can't hallucinate | rigid; limited by label gaps | **Baseline** |
| CLIP zero-shot over a list of events | fast, mobile-friendly | only picks from a list we write | Used for **evaluation** instead |
| Literal captioners (BLIP, Florence-2) | small, fast | describe ("a boy in a kitchen") rather than title; one image at a time | Rejected |
| Supervised models (boosted trees, fine-tuning) | strong with labels | **no caption labels exist**; with 4 album names it would just learn the album | Rejected |
| **Small local VLM, hybrid** | sees pixels, open vocabulary, whole page, zero-shot, private | slower; can hallucinate | **Main approach** |
| Large hosted VLM | best quality | photos leave our infrastructure; cost per call | "Even better" teacher (§6) |

## 3. Implementation

```
image paths → load EXIF (time, GPS) + Rekognition labels
            → facts in code: place (offline GeoNames lookup) + date phrase
            → activity phrase: baseline rules | VLM (photos + label hints) → guard-rail
            → "{phrase} {at|in} {place}, {date}"
```

Key decisions:
- **Facts in code, description in the model.** VLMs invent dates and places; code can't. The prompt forbids them and a guard-rail strips any dates the model still adds.
- **Date** = the most specific phrase true for every photo ("8th March 2018" → "March 2018" → "Summer 2018" → "2018-2019"). **Place** = the town if photos are within 30 km, else the country.
- **Qwen3-VL-2B** (Apache-2.0): among the strongest ~2B VLMs and small enough for a CPU. Greedy decoding for repeatability; images shrunk to 448 px for speed.
- **Docker, CPU, `--network none`**, mirroring "photos never leave our infrastructure". float32 because the M1 CPU lacks fast bfloat16. A native Apple-GPU run crashed in PyTorch, so it was dropped.

## 4. Evaluation

There's no ground truth, so I use several checks that each catch a different failure, scored on a held-out set with honest uncertainty.

### 4.1 Metrics and why each was chosen

**Headline metrics** (the three I trust most):

| Metric | Question | Why this one | Limitation |
|---|---|---|---|
| **Blind human rating** (accuracy, specificity, "would keep", 1-5; captions shown as A/B in random order) | Is it right, and would a customer keep it? | closest to ground truth; catches failures no metric does | **built but not run in the time box** (see below); needs independent raters |
| **CLIPScore** on the activity phrase | Does the text fit these photos? | published, reference-free, correlates with human judgement; from a *different* model than the captioner, so an independent judge; works on any album | blind to dates and places; favours literal text |
| **Generic-title rate** ("Memories", "Family time") | Is it specific? | objective; needs no knowledge of the album, so it generalises; measures the failure customers would hate | exact match on a short list that includes the baseline's own fallbacks; the VLM's "Family fun", "Family moment", "Family together" (3 of 44) are near-generic but not counted, so its true rate is nearer 0.07 |

CLIPScore = 2.5 × max(cosine similarity, 0), as defined by Hessel et al. (2021). The 2.5 only rescales CLIP's typical 0.2-0.4 range to roughly 0-1, so it changes no comparison. For multi-photo pages I average the photos' embeddings.

The human rating is fully built (`./run.sh human sheet` makes a blind A/B sheet of 20 test pages; `./run.sh human score` scores it) but was not run: a single rater who also built the system is a weak, biased judge, and the right version needs 2-3 independent raters. So the results below rest on the automatic metrics, and human rating is first on the list of what's left.

**Not run, but worth adding: a larger VLM as judge.** A stronger vision-language model (e.g. Qwen3-VL-32B or a frontier model) is shown the photos and both captions and asked which is more accurate and specific. It scales to thousands of pages, can explain its verdicts, and judges the whole caption including date and place, which CLIPScore can't. I couldn't run a model that size on a laptop CPU in the time box. Known biases need controlling: it favours whichever caption is shown first (so show both orders), prefers longer text, and prefers its own model family (so use a different family from the captioner). It should be calibrated against a small set of human ratings before it's trusted.

**Supporting checks:**

| Check | Why kept | Why not headline |
|---|---|---|
| Event accuracy (phrase contains an album keyword, e.g. "beach") | cheap, objective topic check | album names are noisy labels; keywords are mine, written after seeing outputs, and specific to these 4 albums; penalises fair paraphrases; lenient on grandkids ("play", "child" count, so "Smile and play" passes; scored strictly the VLM gets 0.6 there, equal to the baseline) |
| Fact leaks (year, month or place inside the phrase, including raw model output) | safety test that the hybrid design holds; measures prompt compliance | 0 by design, so it can't rank methods; place list is dataset-specific |
| Discrimination (phrase fits its own page better than other albums') | catches captions that fit anything | saturated (~1.0) on 4 very different albums |
| Latency, length | cost and printability | not quality |

Not used: BLEU/CIDEr (need reference captions we don't have); a VLM judge (see above).

### 4.2 Protocol: making the numbers trustworthy

- **Held-out test set:** 44 pages built only from photos that never appeared on a dev page, each used once, run once with the prompt frozen. Pages are random draws from one album (plus 4 mixed-album pages, too few to score and left out of event accuracy), not pages real customers made, so they are cleaner than production. The 68 dev pages were used for building and tuning. Splitting by *photo*, not page, matters because the same photo appears on several dev pages.
- **Clustered confidence intervals:** pages from one album share an event, place and date, so the effective sample is **4 events, not 44 pages**. I bootstrap albums, then pages within them, and compare methods on the same pages (paired differences). With only 4 clusters these intervals are indicative rather than exact (likely too narrow; a [0, 0] interval just means no failures were seen).
- **Leakage found and handled:**
  - The baseline rules were written after seeing all the data. A **leave-one-album-out** test removes each album's rule and re-scores that album.
  - Prompt v1's examples ("Birthday party in the garden") were copied word for word on 8 of 15 party pages. Prompt v2 uses unrelated examples, and the v1 run is kept as an ablation (`outputs/`).

### 4.3 Results (held-out test set, `outputs/test/eval/summary.md`)

| Metric | Baseline | VLM | VLM − baseline (95% CI) |
|---|---|---|---|
| **Generic-title rate** | 0.30 | **0.00** | **−0.30 [−0.55, −0.05]** |
| **CLIPScore (phrase)** | 0.65 | **0.69** | +0.04 [−0.02, +0.11] |
| Event accuracy | 0.70 | **0.88** | +0.18 [−0.12, +0.50] |
| Fact leaks (raw and cleaned) | 0 | 0 | |
| Latency per page (mean / p95) | 0.04 s | 26 s / 40 s | first page includes model loading |

- **Leave-one-album-out:** without its album-specific rules, the baseline scores **0 on every album** (from 0.4-1.0). The VLM has no per-album rules, so it doesn't depend on someone anticipating the occasion. This is the strongest argument for the VLM.
- **Per album:** the VLM wins on beach (1.0 vs 0.4), skiing and grandkids; the baseline wins on the party album (1.0 vs 0.8).

### Example outputs (held-out test set)

A representative mix of wins, ties and failures. All 44 pages: `outputs/test/captions_*.jsonl`.

| Page (photos) | Baseline | VLM | Note |
|---|---|---|---|
| beach-01 (3) | Family time at Bondi Beach, 8th March 2018 | Beach day with the dog at Bondi, 8th March 2018 | VLM sees what labels missed |
| beach-04 (2) | Memories at Bondi Beach, 8th March 2018 | Beach fun at Bondi, 8th March 2018 | baseline fell back to generic |
| skiing-01 (1) | Memories in Yuzawa, 7th February 2020 | Skiing on the mountain, Yuzawa, 7th February 2020 | same |
| grandkids-01 (3) | Baking at home in Knutsford, 13-14 September 2018 | Cookie bake day in Knutsford, 13-14 September 2018 | both good; date spans two days |
| party-00 (3) | Birthday party in Brockley, 7th February 2019 | Birthday party in Brockley, 7th February 2019 | identical |
| party-02 (3) | Birthday party in Brockley, 2018-2019 | Family picnic in Brockley, 2018-2019 | VLM misses the party; noisy timestamps give a vague date |
| skiing-09 (1) | Memories in Yuzawa, 7th February 2020 | Friends enjoying a drink together in Yuzawa, 7th February 2020 | fair title, but scored wrong by the keyword check |
| beach-09 (1) | Beach day at Bondi, 8th March 2018 | Father and Son by the Sea at Bondi Beach, 8th March 2018 | unverifiable relationship; casing guard-rail missed it |
| grandkids-07 (1) | Family time in Knutsford, 13th September 2018 | Mom and child in Knutsford, 13th September 2018 | unverifiable relationship (and US spelling) |
| mixed-03 (2) | Baking at home, 2018-2019 | Snowy adventure, 2018-2019 | ski + baking page: both title one photo; no shared place, so none shown |

### 4.4 Failure analysis

| Failure | Example | Fix |
|---|---|---|
| Baseline goes generic when labels miss the scene | "Family time at Bondi Beach" (6 of 10 beach pages) | use pixels (the VLM) |
| **VLM claims relationships it can't know; no automatic check caught it** | "Mom and child", "Father and son by the sea" | ban relationship words, or use the user's own face labels |
| VLM titles one photo on mixed pages | "Beach day" for a beach + ski page | detect mixed pages (date or GPS spread) and ask for a generic title |
| Fair titles scored wrong by the keyword check | "Family picnic" (party), "Friends enjoying a drink" (ski) | label noise in the metric; human ratings would settle it |
| Facts faithfully repeat wrong metadata | "…at Bondi" on photos showing Table Mountain, Cape Town | flag pages where a landmark or scene contradicts the GPS; let the user edit |
| Clumsy dates from noisy timestamps | "…Brockley, 2018-2019" | ignore outlier timestamps |

## 5. Production and observability

**Deployment:** a tiered design.
- The facts layer and baseline always run on the phone: instant, offline, private, and always available as a fallback.
- The VLM phrase runs on the phone where it can (a ≤1B model quantised to 4-bit, via Core ML or MLX), otherwise on our own GPUs from a downsized image that is deleted after use.
- Captions are generated **asynchronously when a book is created**, so a few seconds per page is acceptable.

**Privacy:**
- The captioner, geocoder and evaluation models already run locally.
- The exception is **Rekognition**: those labels came from AWS, so photos went to a third party. I'd replace it with on-device labelling (Apple Vision, ML Kit), or drop the hints if an ablation shows the VLM doesn't need them.
- Logs hold captions and metrics, never images.

**Offline mobile suitability:**

| Component | On the phone? |
|---|---|
| EXIF, date phrasing, baseline | yes, pure code |
| Reverse geocoding | yes, bundled table (a few MB) |
| Label hints | yes, OS image labelling |
| VLM phrase | recent phones only (quantised ≤1B model); older phones fall back to the baseline |

**Latency and cost:** the VLM costs thousands of times the baseline's compute. That's only worth it if customers edit fewer titles, so ship it behind an A/B test. On-device inference costs us nothing per call but adds ~300-500 MB to the app.

**Monitoring:**
- **Product (the real ground truth):** title edit rate and edit distance, and order conversion, per model and prompt version.
- **Model health:** latency p50/p95, fallback rate, empty-output rate, fact-leak rate, and drift in the mix of phrases.
- **Release gate:** this repo's evaluation suite run on a fixed, consented test set before any model or prompt change ships.

**Iteration loop:** ship behind a flag → collect edits and kept titles → use them as labels for evaluation and fine-tuning → gate → A/B test.

## 6. Even better, with more time and resources

1. **Distillation:** a large VLM, run inside our infrastructure on consented photos, writes high-quality titles; a ≤1B on-device model is fine-tuned on them, then quantised.
2. **Learn from users:** kept and edited titles become training labels and real ground truth (e.g. preference tuning: edited title preferred over generated).
3. **Album-level context:** caption the whole trip first, then derive page titles, so they're consistent across a book.
4. **Privacy-first split with CLIP embeddings:** run only a small image encoder (e.g. MobileCLIP) on the phone and send the image *vector*, not the photo, to our servers, where it is compared with a large bank of text embeddings for occasions and activities (zero-shot, as in my CLIPScore metric). The photo never leaves the device and the payload is tiny. Trade-offs: it picks from a fixed list rather than writing free text, so titles are less varied; and embeddings can be partly inverted, so they're still treated as personal data (encrypted, not stored). Because the text bank can be precomputed, the comparison could even run fully on the phone.
5. **Personalisation:** names from the user's face groups ("Lily's 5th birthday"), knowing where home is ("Trip to Japan"), richer places (landmarks).

## 7. Conclusions

- The hybrid works: dates and places always match the metadata, and the VLM adds what metadata can't. Metadata can itself be wrong, though (the beach album is captioned Bondi but shows Cape Town).
- The VLM is **clearly more specific**, and it **generalises to occasions nobody wrote rules for**. It looks better on relevance and accuracy too, but 4 albums can't prove it; customer edit rates are the real test.
- The evaluation surfaced problems a single metric would have hidden: a leaking prompt, a baseline fitted to its own data, and unverifiable relationship claims.
- Cost is the main trade-off. It's fine for an asynchronous batch job; the route to production is a small quantised model on the phone, with the baseline as fallback.

## 8. What's left, prioritised

1. Run the human rating (tool already built) with 2-3 independent raters and report agreement (e.g. Krippendorff's alpha).
2. Guard-rail for relationship words.
3. Ablation without Rekognition hints (this decides the privacy story).
4. Fix mixed pages (detect them, then ask for a generic title).
5. Quality vs latency curve for on-device: smaller model, 4-bit quantisation.
6. Add a larger-VLM judge (pairwise, both orders, different model family), calibrated against the human ratings; it would also replace the keyword check, so the evaluation generalises to unseen albums.
7. Unit tests for date and place phrasing.
