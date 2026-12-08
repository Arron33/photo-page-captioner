# Evaluation summary

| method   |   event_acc |   generic_rate |   fact_leak_in_phrase |   raw_model_leak |   unique_events_per_album |   event_entropy_bits |   mean_words |   max_chars |   latency_mean_s |   latency_p95_s |   clipscore_full |   clipscore_event |   discrimination |
|:---------|------------:|---------------:|----------------------:|-----------------:|--------------------------:|---------------------:|-------------:|------------:|-----------------:|----------------:|-----------------:|------------------:|-----------------:|
| baseline |       0.7   |          0.318 |                     0 |              nan |                      2    |                0.763 |        6.795 |          49 |            0.037 |           0.005 |            0.598 |             0.646 |            0.918 |
| vlm      |       0.875 |          0     |                     0 |                0 |                      7.75 |                2.803 |        7.295 |          62 |           25.805 |          39.583 |            0.627 |             0.683 |            0.989 |

## Uncertainty (two-stage bootstrap clustered by album)

| method         | metric           |   mean | 95% CI         |
|:---------------|:-----------------|-------:|:---------------|
| baseline       | event_correct    |  0.7   | [0.45, 0.95]   |
| baseline       | generic          |  0.3   | [0.05, 0.55]   |
| baseline       | clip_score_event |  0.652 | [0.60, 0.70]   |
| vlm            | event_correct    |  0.875 | [0.75, 0.97]   |
| vlm            | generic          |  0     | [0.00, 0.00]   |
| vlm            | clip_score_event |  0.692 | [0.66, 0.72]   |
| vlm - baseline | event_correct    |  0.175 | [-0.12, 0.50]  |
| vlm - baseline | generic          | -0.3   | [-0.55, -0.05] |
| vlm - baseline | clip_score_event |  0.04  | [-0.02, 0.11]  |

## Event accuracy by album

| album                 |   baseline |   vlm |
|:----------------------|-----------:|------:|
| day-at-beach          |        0.4 |   1   |
| garden-birthday-party |        1   |   0.8 |
| skiing-holiday        |        0.8 |   0.9 |
| summer-with-grandkids |        0.6 |   0.8 |

## Example captions (first 3 pages per album + mixed)

| id                            | baseline                                          | vlm                                                        |
|:------------------------------|:--------------------------------------------------|:-----------------------------------------------------------|
| test-day-at-beach-00          | Beach day at Bondi, 8th March 2018                | Family beach day at Bondi, 8th March 2018                  |
| test-day-at-beach-01          | Family time at Bondi Beach, 8th March 2018        | Beach day with the dog at Bondi, 8th March 2018            |
| test-day-at-beach-02          | Family time at Bondi Beach, 8th March 2018        | Family on the beach, Bondi, 8th March 2018                 |
| test-garden-birthday-party-00 | Birthday party in Brockley, 7th February 2019     | Birthday party in Brockley, 7th February 2019              |
| test-garden-birthday-party-01 | Birthday party in Brockley, 7th February 2019     | Family birthday celebration in Brockley, 7th February 2019 |
| test-garden-birthday-party-02 | Birthday party in Brockley, 2018-2019             | Family picnic in Brockley, 2018-2019                       |
| test-mixed-00                 | Family time in United Kingdom, 2018-2019          | Family together in United Kingdom, 2018-2019               |
| test-mixed-01                 | Skiing trip, 2018-2020                            | Family on the beach, 2018-2020                             |
| test-mixed-02                 | Family time, 2018-2020                            | Beach day, 2018-2020                                       |
| test-mixed-03                 | Baking at home, 2018-2019                         | Snowy adventure, 2018-2019                                 |
| test-skiing-holiday-00        | Skiing trip in Yuzawa, 7th February 2020          | Skiing in the Snow, Yuzawa, 7th February 2020              |
| test-skiing-holiday-01        | Memories in Yuzawa, 7th February 2020             | Skiing on the mountain, Yuzawa, 7th February 2020          |
| test-skiing-holiday-02        | Skiing trip in Yuzawa, 7th February 2020          | Snowy day fun in Yuzawa, 7th February 2020                 |
| test-summer-with-grandkids-00 | Baking at home in Knutsford, 13-14 September 2018 | Cooking and celebrating in Knutsford, 13-14 September 2018 |
| test-summer-with-grandkids-01 | Baking at home in Knutsford, 13-14 September 2018 | Cookie bake day in Knutsford, 13-14 September 2018         |
| test-summer-with-grandkids-02 | Family time in Knutsford, 13th September 2018     | Family fun in Knutsford, 13th September 2018               |

## Failure cases (event judged wrong)

| method   | id                            | caption                                                        |
|:---------|:------------------------------|:---------------------------------------------------------------|
| baseline | test-day-at-beach-01          | Family time at Bondi Beach, 8th March 2018                     |
| baseline | test-day-at-beach-02          | Family time at Bondi Beach, 8th March 2018                     |
| baseline | test-day-at-beach-03          | Family time at Bondi Beach, 8th March 2018                     |
| baseline | test-day-at-beach-04          | Memories at Bondi Beach, 8th March 2018                        |
| baseline | test-day-at-beach-07          | Family time at Bondi Beach, 8th March 2018                     |
| baseline | test-day-at-beach-08          | Family time at Bondi Beach, 8th March 2018                     |
| baseline | test-skiing-holiday-01        | Memories in Yuzawa, 7th February 2020                          |
| baseline | test-skiing-holiday-09        | Memories in Yuzawa, 7th February 2020                          |
| baseline | test-summer-with-grandkids-02 | Family time in Knutsford, 13th September 2018                  |
| baseline | test-summer-with-grandkids-06 | Family time in Knutsford, 13th September 2018                  |
| baseline | test-summer-with-grandkids-07 | Family time in Knutsford, 13th September 2018                  |
| baseline | test-summer-with-grandkids-09 | Family time in Knutsford, 13th September 2018                  |
| vlm      | test-garden-birthday-party-02 | Family picnic in Brockley, 2018-2019                           |
| vlm      | test-garden-birthday-party-05 | Family picnic in Brockley, 7th February 2019                   |
| vlm      | test-skiing-holiday-09        | Friends enjoying a drink together in Yuzawa, 7th February 2020 |
| vlm      | test-summer-with-grandkids-02 | Family fun in Knutsford, 13th September 2018                   |
| vlm      | test-summer-with-grandkids-09 | Family moment in Knutsford, 13th September 2018                |
