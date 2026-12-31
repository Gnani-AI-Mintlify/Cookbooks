# About this data

**This is an unofficial timetable. Check with [Delhi Metro](https://www.delhimetrorail.com/) before you travel.** Delhi Metro Rail Corporation (DMRC) didn't make it, check it or approve it.

## Where it comes from

- **File:** `metro-india-metro.zip`, from the [Delhi folder of India_GTFS](https://github.com/reclaimchennai/India_GTFS/tree/main/delhi), taken on 25 December 2026. Its version is `2026-12-07-5276f57`, and it covers 7 December 2026 to 7 December 2027.
- **sha256 of that file:** `80ae0c4905e4f06c6ee1e61cb3583eca6c1811d6ddfef63e12c854efa15c76e3`
- **Made by:** [India Metro (reclaim.city)](https://metro.reclaim.city/). Its page says the stations and tracks come from [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors.

## Licence

This folder is a changed extract of that database. Everything in it, including `city_names.json`, is under the **Open Database License (ODbL) 1.0**: https://opendatacommons.org/licenses/odbl/1-0/

In short: you may use, share and change it, also for business. You must give credit, keep this notice, and share a changed version of the data under the same licence. If you publish something made from it, show this near it:

> Contains information from the India Metro (reclaim.city) Delhi timetable, unofficial, made available under the Open Database License (ODbL). Stations: © OpenStreetMap contributors.

**The licence covers only this folder.** The program and the other files keep the Apache License 2.0 of the cookbooks. This is a plain summary, not legal advice.

## What was changed

- Only two of the 17 lines were kept: the **Yellow Line** and the **Airport Express**, with every trip on them.
- Only the files the route finder reads were kept. Fares, shapes and translations were left out.
- `city_names.json` was added: the station names in four languages, and other names people use. The Hindi, Kannada and Tamil were written for this cookbook, and no native speaker has checked them.
- No time in the timetable was changed.

To make the same files again from the zip, run this in the cookbook's folder: `python find_route.py extract metro-india-metro.zip --routes yellow,airport --out my_delhi`

## How it compares with DMRC

On 25 December 2026, these were compared with the journey planner on DMRC's website, for Monday 28 December 2026.

| What | This timetable | DMRC's planner |
|---|---|---|
| Stations and their order, both lines | 37 and 7 | The same |
| Yellow Line, first and last from both ends | 6:00 and 23:00 | The same |
| Last train, Rajiv Chowk to Millennium City Centre | 23:39 | **23:33** |
| Last train, Rajiv Chowk to Samaypur Badli | 23:55 | **23:49** |
| Last train, Hauz Khas to Samaypur Badli | 23:34 | **23:30** |
| Last train, Kashmere Gate to Millennium City Centre | 23:28 | **23:24** |
| Last train, New Delhi to Airport Terminal 3 | 23:40 | The same |
| Last train, Airport Terminal 3 to New Delhi | 23:22 | **23:21** |
| First train, New Delhi to Airport Terminal 3 | 4:45 | **5:00** |
| First train, Rajiv Chowk to Millennium City Centre | 6:39 | **5:48** |
| First train, Hauz Khas to Samaypur Badli | 6:34 | **5:44** |
| New Delhi to Airport Terminal 3, time on the train | 23 minutes | **16 to 18 minutes** |
| Samaypur Badli to Millennium City Centre, time on the train | 94 minutes | **82 to 86 minutes** |
| Changing trains at New Delhi | 6 minutes | **10 minutes** |

The planner's own figures vary a little between questions. Because of these differences, the program asks riders to be there 10 minutes before a last train, counts 10 minutes for the change at New Delhi, and says "about". It does **not** know about the earlier first trains in the middle of the Yellow Line, so it never says a first-train time and sends riders to Delhi Metro instead. The timetable has no public holidays in it either.
