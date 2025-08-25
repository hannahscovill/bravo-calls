# airports-service

I attempted to find APIs or ways to export the data and came up empty.
I think I got really close with the [Airport Data and Information Portal (AIDP)](https://adip.faa.gov/agis/portal) but then,
![access denied](documentation/aidpAccessDenied.png)

My reaction:

![I want it now!](https://media.tenor.com/7Bbwp48MYokAAAAe/want-it-i-want-it.png)

So, we scrape.

### Sources

| Description       | Link                                                                                                                     | Source |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------ | ------ |
| List of airports¹ | [Airport/Facility Directory](https://www.faa.gov/air_traffic/flight_info/aeronav/digital_products/dafd/search/advanced/) | FAA    |
| Airport details   | [Aeronautical Information Services](https://nfdc.faa.gov/nfdcApps/services/ajv5/airportDisplay.jsp?airportId=pdx)        | FAA    |

1. Why didn't I go with something like this [Wikipedia page](https://en.wikipedia.org/wiki/List_of_airports_in_the_United_States) titled "List of airports in the United States" or this [Kaggle Dataset](https://www.kaggle.com/datasets/aravindram11/list-of-us-airports)?
   - Why not go closer to the source? Also, neither of them have a ton of smaller airports which account for the majority of the flying a student pilot who would use this app would use.

Also of note, the FAA is reporting 116 results for Oregon in their airport directory while [SkyVector](https://skyvector.com/airports/United%20States) seems to have 441. 🤔 That'll be something to revisit.

These steps should eventually be combined but for now there are the two steps.

1. Get all the airports, then
2. Get the runways and weather for each airport we got from the directory

## Scraping the Directory of Airports

Ultimately everyting I've written for scraping is designed with the thought of throwing it into a lambda that would be triggered by events that look like:

```json
{
  "state_code": "OR",
  "start_with_page": 1
}
```

This funtion allows you to set a max number of pages to scrape at a time so you don't time out or lose too much processed data if something goes wrong. This should move to a lambda environment variable if this were deployed.

## Airport Details

While these are still seperate steps, I guess the events for getting the details would just be a list of airport codes to scrape for. This would effectively allow the batch size to be controlled by the length of the list in our triggering event.

Sample event:

```json
["00S", "03S", "05S", "12S", "16S", "17S", "1O0", "1S8", "22S", "24S"]
```

Just because I have it handy, all of Oregon's events sized at 10 would look like
```json
[
    ["00S", "03S", "05S", "12S", "16S", "17S", "1O0", "1S8", "22S", "24S"],
    ["25U", "26U", "28U", "2S2", "2S6", "2S7", "35S", "3S4", "3S6", "3S7"],
    ["3S8", "3S9", "45S", "4S1", "4S2", "4S4", "4S7", "4S9", "56S", "5S0"],
    ["5S1", "5S2", "5S4", "5S5", "5S6", "61J", "61S", "62S", "64S", "6K5"],
    ["6S2", "6S4", "6S6", "77S", "7S3", "7S5", "7S9", "8S3", "8S4", "9S3"],
    ["9S9", "KAST", "KBDN", "KBKE", "KBNO", "KBOK", "KCVO", "KCZK", "KDLS", "KEUG"],
    ["KGCD", "KHIO", "KHRI", "KJSY", "KLGD", "KLKV", "KLMT", "M50", "KMFR", "KMMV"],
    ["O29", "O48", "O62", "O68", "KONO", "KONP", "OR8", "OR9", "KOTH", "KPDT"],
    ["KPDX", "KPFC", "R03", "R33", "KRBG", "KRDM", "KREO", "S03", "S05", "S12"],
    ["S21", "S30", "S33", "S39", "S45", "S48", "S49", "KSLE", "KSPB", "KTMK"],
    ["KTTD", "KUAO"]
 ]
```

<!-- I like using jupyter When web scraping because it makes it easier to test out smaller snippets for different access patterns & string manipulation with bs4. So if you see a stray .ipynb, that's why. -->
