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

If the directory data were persisted into postgres and this stayed as a two-part process, I'd probably want to see sample events like:
```json
["00S", "03S", "05S", "12S", "16S", "17S", "1O0", "1S8", "22S", "24S"]
```

But really the events for now will be the whole output of the directory search so we can add to it.
```json
{"Ident(ICAO)": "00S",
 "City": "MC KENZIE BRIDGE",
 "State": "OR",
 "Airport": "MC KENZIE BRIDGE STATE",
 "NavAid": "",
 "Chart": "KLAMATH FALLS",
 "Vol/BackPages": "NW,http://aeronav.faa.gov/afd/07aug2025/NW_rear_07aug2025.pdf",
 "Airport/NavAid/NoticesListing": "nw_190_07AUG2025,http://aeronav.faa.gov/afd/07aug2025/nw_190_07AUG2025.pdf"}
```

<!-- I like using jupyter When web scraping because it makes it easier to test out smaller snippets for different access patterns & string manipulation with bs4. So if you see a stray .ipynb, that's why. -->
