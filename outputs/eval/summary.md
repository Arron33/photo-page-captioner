# Evaluation summary

| method   |   event_acc |   generic_rate |   fact_leak_in_phrase |   raw_model_leak |   unique_events_per_album |   event_entropy_bits |   mean_words |   max_chars |   latency_mean_s |   latency_p95_s |   clipscore_full |   clipscore_event |   discrimination |
|:---------|------------:|---------------:|----------------------:|-----------------:|--------------------------:|---------------------:|-------------:|------------:|-----------------:|----------------:|-----------------:|------------------:|-----------------:|
| baseline |       0.617 |          0.324 |                     0 |              nan |                      3.5  |                1.198 |        6.647 |          49 |            0.018 |           0.007 |            0.609 |             0.651 |            0.884 |
| vlm      |       0.767 |          0     |                     0 |                0 |                      9.75 |                2.965 |        8.074 |          66 |           39.996 |          63.774 |            0.667 |             0.726 |            0.998 |

## Uncertainty (two-stage bootstrap clustered by album)

| method         | metric           |   mean | 95% CI         |
|:---------------|:-----------------|-------:|:---------------|
| baseline       | event_correct    |  0.617 | [0.37, 0.85]   |
| baseline       | generic          |  0.333 | [0.05, 0.62]   |
| baseline       | clip_score_event |  0.653 | [0.61, 0.71]   |
| vlm            | event_correct    |  0.767 | [0.45, 1.00]   |
| vlm            | generic          |  0     | [0.00, 0.00]   |
| vlm            | clip_score_event |  0.734 | [0.66, 0.79]   |
| vlm - baseline | event_correct    |  0.15  | [-0.13, 0.47]  |
| vlm - baseline | generic          | -0.333 | [-0.62, -0.05] |
| vlm - baseline | clip_score_event |  0.08  | [0.02, 0.13]   |

## Event accuracy by album

| album                 |   baseline |   vlm |
|:----------------------|-----------:|------:|
| day-at-beach          |       0.4  |  1    |
| garden-birthday-party |       0.87 |  0.73 |
| skiing-holiday        |       0.8  |  1    |
| summer-with-grandkids |       0.4  |  0.33 |

## Example captions (first 3 pages per album + mixed)

| id                       | baseline                                          | vlm                                                              |
|:-------------------------|:--------------------------------------------------|:-----------------------------------------------------------------|
| day-at-beach-00          | Beach day at Bondi, 8th March 2018                | Family beach day at Bondi, 8th March 2018                        |
| day-at-beach-01          | Beach day at Bondi, 8th March 2018                | Surfing joy at Bondi Beach, 8th March 2018                       |
| day-at-beach-02          | Beach day at Bondi, 8th March 2018                | Beach family fun at Bondi, 8th March 2018                        |
| garden-birthday-party-00 | Birthday party in Brockley, 7th February 2019     | Birthday party in the garden in Brockley, 7th February 2019      |
| garden-birthday-party-01 | Birthday party in Brockley, 7th February 2019     | Birthday party in the garden in Brockley, 7th February 2019      |
| garden-birthday-party-02 | Birthday party in Brockley, 7th February 2019     | Family garden time in Brockley, 7th February 2019                |
| mixed-00                 | Skiing trip, 2018-2019                            | Skiing with the family, 2018-2019                                |
| mixed-01                 | Skiing trip, 2019-2020                            | Skiing in the snow, 2019-2020                                    |
| mixed-02                 | Skiing trip, 2018-2020                            | Skiing with the family, 2018-2020                                |
| mixed-03                 | Skiing trip, 2018-2019                            | Skiing with the family, 2018-2019                                |
| mixed-04                 | Family time, 2018-2020                            | Skiing with the family, 2018-2020                                |
| mixed-05                 | Picnic in United Kingdom, 2018-2019               | Family mealtime in United Kingdom, 2018-2019                     |
| mixed-07                 | Family time, 2018-2019                            | Family beach day, 2018-2019                                      |
| skiing-holiday-00        | Skiing trip in Yuzawa, 7th February 2020          | Skiing with friends in Yuzawa, 7th February 2020                 |
| skiing-holiday-01        | Skiing trip in Yuzawa, 7th February 2020          | Skiing together in Yuzawa, 7th February 2020                     |
| skiing-holiday-02        | Skiing trip in Yuzawa, 7th February 2020          | Skiing together in Yuzawa, 7th February 2020                     |
| summer-with-grandkids-00 | Baking at home in Knutsford, 14th September 2018  | Cookie adventure in Knutsford, 14th September 2018               |
| summer-with-grandkids-01 | Baking at home in Knutsford, 13-14 September 2018 | Couch time with the boy in Knutsford, 13-14 September 2018       |
| summer-with-grandkids-02 | Family time in Knutsford, 13th September 2018     | Cloudy Day in the Neighborhood in Knutsford, 13th September 2018 |

## Failure cases (event judged wrong)

| method   | id                       | caption                                                          |
|:---------|:-------------------------|:-----------------------------------------------------------------|
| baseline | day-at-beach-03          | Family time at Bondi Beach, 8th March 2018                       |
| baseline | day-at-beach-04          | Family time at Bondi Beach, 8th March 2018                       |
| baseline | day-at-beach-06          | Family time at Bondi Beach, 8th March 2018                       |
| baseline | day-at-beach-07          | Family time at Bondi Beach, 8th March 2018                       |
| baseline | day-at-beach-08          | Memories at Bondi Beach, 8th March 2018                          |
| baseline | day-at-beach-10          | Family time at Bondi Beach, 8th March 2018                       |
| baseline | day-at-beach-11          | Family time at Bondi Beach, 8th March 2018                       |
| baseline | day-at-beach-12          | Family time at Bondi Beach, 8th March 2018                       |
| baseline | day-at-beach-13          | Family time at Bondi Beach, 8th March 2018                       |
| baseline | garden-birthday-party-13 | Picnic in Brockley, 7th February 2019                            |
| baseline | garden-birthday-party-14 | Family time in Brockley, 7th February 2019                       |
| baseline | skiing-holiday-03        | Picnic in Yuzawa, 7th February 2020                              |
| baseline | skiing-holiday-07        | Family time in Yuzawa, 7th February 2020                         |
| baseline | skiing-holiday-10        | Beach day in Yuzawa, 7th February 2020                           |
| baseline | summer-with-grandkids-02 | Family time in Knutsford, 13th September 2018                    |
| baseline | summer-with-grandkids-03 | Family time in Knutsford, 13th September 2018                    |
| baseline | summer-with-grandkids-05 | Memories in Knutsford, 13-14 September 2018                      |
| baseline | summer-with-grandkids-06 | Family time in Knutsford, 13-14 September 2018                   |
| baseline | summer-with-grandkids-07 | Memories in Knutsford, 14th September 2018                       |
| baseline | summer-with-grandkids-08 | Family time in Knutsford, 13th September 2018                    |
| baseline | summer-with-grandkids-11 | Family time in Knutsford, 13-14 September 2018                   |
| baseline | summer-with-grandkids-13 | Family time in Knutsford, 13th September 2018                    |
| baseline | summer-with-grandkids-14 | Memories in Knutsford, 14th September 2018                       |
| vlm      | garden-birthday-party-02 | Family garden time in Brockley, 7th February 2019                |
| vlm      | garden-birthday-party-06 | Family meal in the garden in Brockley, 7th February 2019         |
| vlm      | garden-birthday-party-13 | Family picnic in Brockley, 7th February 2019                     |
| vlm      | garden-birthday-party-14 | Garden family meal in Brockley, 7th February 2019                |
| vlm      | summer-with-grandkids-01 | Couch time with the boy in Knutsford, 13-14 September 2018       |
| vlm      | summer-with-grandkids-02 | Cloudy Day in the Neighborhood in Knutsford, 13th September 2018 |
| vlm      | summer-with-grandkids-05 | Family fun at home in Knutsford, 13-14 September 2018            |
| vlm      | summer-with-grandkids-06 | Family fun in Knutsford, 13-14 September 2018                    |
| vlm      | summer-with-grandkids-08 | Family moment in Knutsford, 13th September 2018                  |
| vlm      | summer-with-grandkids-09 | Family moments in Knutsford, 13th September 2018                 |
| vlm      | summer-with-grandkids-10 | Joyful moment in Knutsford, 13-14 September 2018                 |
| vlm      | summer-with-grandkids-11 | Couch time with the family in Knutsford, 13-14 September 2018    |
| vlm      | summer-with-grandkids-12 | Family moments in Knutsford, 13-14 September 2018                |
| vlm      | summer-with-grandkids-13 | Family selfie moment in Knutsford, 13th September 2018           |
