# EDA report

- Photos: 313 across 4 albums
- Photos with timestamp: 313, with GPS: 313
- Distinct Rekognition labels: 336; labels per photo: median 15, min 4, max 44
- Label confidence: median 81.2, 34% below 70

## Per album

| album | photos | first | last | distinct days | GPS points | place | median people |
|---|---|---|---|---|---|---|---|
| day-at-beach | 60 | 2018-03-08 14:54:32 | 2018-03-08 14:54:42 | 1 | 1 | Bondi Beach, Australia | 2 |
| garden-birthday-party | 67 | 2018-08-20 17:58:02 | 2019-02-07 16:08:23 | 2 | 1 | Brockley, United Kingdom | 3 |
| skiing-holiday | 68 | 2019-01-22 19:13:35 | 2020-02-07 16:10:42 | 2 | 1 | Yuzawa, Japan | 4 |
| summer-with-grandkids | 118 | 2018-09-13 11:26:44 | 2018-09-14 11:43:45 | 2 | 2 | Knutsford, United Kingdom | 1 |

## Most common and most distinctive labels per album

**day-at-beach**
- common: Human (100%), Person (100%), People (90%), Family (65%), Female (45%), Face (42%), Apparel (40%), Clothing (40%), Photo (40%), Photography (40%)
- distinctive: Swimwear (18%), Tourist (20%), Exercise (10%), Spring Break (10%), Working Out (10%), Water (17%), Heel (8%), Coast (15%), Ocean (15%), Sea (15%)

**garden-birthday-party**
- common: Human (100%), Person (100%), People (97%), Apparel (72%), Clothing (72%), Hat (69%), Party Hat (55%), Female (42%), Food (42%), Girl (40%)
- distinctive: Party Hat (55%), Birthday Party (36%), Cake (19%), Hat (69%), Leisure Activities (28%), Dessert (19%), Birthday Cake (9%), Food (42%), Picnic (16%), Ball (7%)

**skiing-holiday**
- common: Human (97%), Person (97%), Outdoors (79%), Apparel (78%), Clothing (78%), Nature (76%), Snow (65%), Sport (54%), Sports (54%), People (53%)
- distinctive: Snow (65%), Mountain (46%), Piste (46%), Ice (40%), Helmet (38%), Mountain Range (34%), Peak (34%), Skiing (34%), Sport (54%), Sports (54%)

**summer-with-grandkids**
- common: Human (99%), Person (99%), Indoors (55%), Apparel (50%), Clothing (50%), Face (50%), Child (44%), Kid (44%), Female (42%), Girl (41%)
- distinctive: Indoors (55%), Bread (28%), Confectionery (25%), Cooktop (25%), Room (25%), Shelf (25%), Sweets (25%), Biscuit (23%), Cookie (23%), Bun (22%)

## Coverage of event-defining labels (share of photos with any of them)

- day-at-beach: 10/60 (17%) have any of ['Beach', 'Sea', 'Ocean', 'Sand', 'Coast']
- garden-birthday-party: 30/67 (45%) have any of ['Birthday Party', 'Party', 'Birthday Cake', 'Cake', 'Balloon', 'Garden']
- skiing-holiday: 46/68 (68%) have any of ['Skiing', 'Ski', 'Snow', 'Mountain', 'Winter']
- summer-with-grandkids: 53/118 (45%) have any of ['Child', 'Kid', 'Family', 'Grass', 'Park']

![labels](labels.png)

![timestamps](timestamps.png)
