import requests
import bs4
import json
import math
import time
from datetime import datetime


def pagination_from_soup(soup, page_number):
    import re
    pattern = r"Showing results (?P<currentMinResult>\d*) - (?P<currentMaxResult>\d*) of (?P<totalResults>\d*)"
    foundString = soup.find(string=re.compile(pattern))
    withCaptureGroups = re.match(pattern, foundString).groupdict()
    pageSize = int(withCaptureGroups['currentMaxResult']) - \
        int(withCaptureGroups['currentMinResult']) + 1
    return {
        'total_pages': math.ceil(int(withCaptureGroups['totalResults'])/pageSize) if withCaptureGroups['totalResults'] != withCaptureGroups['currentMaxResult'] else page_number,
        'results_per_page': pageSize
    }


def soup_from_state_and_page_number(state_code, page_number):
    site_response = requests.get(
        f'https://www.faa.gov/air_traffic/flight_info/aeronav/digital_products/dafd/search/results/?cycle=2508&state={state_code}&page={page_number}')
    soup = bs4.BeautifulSoup(site_response.content, features='html.parser')
    metadata = {
        'page_number': page_number,
        **pagination_from_soup(soup, page_number)
    }
    print(metadata)
    return {
        'soup': soup,
        **metadata
    }


def data_from_results_table(results_table):
    prettified_headers = []
    airports = []
    for table_row in results_table.find_all('tr'):
        airport_tds = []
        for table_data_cell in table_row.children:
            match table_data_cell.name:
                case 'th':
                    prettified_headers.append(''.join([headerText for headerText in table_data_cell.text.split(
                    ) if headerText != 'Sort' and headerText != 'Asc']))
                case 'td':
                    links = table_data_cell.find_all('a', href=True)
                    text_with_links = ';'.join(
                        [f'{d.text},{d['href']}' for d in links])
                    td_value = ' '.join(table_data_cell.text.split())
                    airport_tds.append(td_value) if len(
                        text_with_links) == 0 else airport_tds.append(text_with_links)
        # skip appending the header row
        if (len(airport_tds) > 0):
            airports.append(airport_tds)
    return [dict(zip(prettified_headers, airport)) for airport in airports]


def write_search_results(results_as_json, state_code, page):
    with open(f'airport_directory_{state_code}_{page}_{formatted_date}.json', 'w') as f:
        f.write(json.dumps(results_as_json))
        f.close()


def save_data_from_soup(soup, page, state_code):
    resultsTable = soup.find(id='resultsTable')
    write_search_results(
        data_from_results_table(resultsTable), state_code, page)


def scrape_it(state_code, starting_page, max_pages_to_scrape):
    if (max_pages_to_scrape < 1):
        print('max pages to scrape is less than 1. No pages scraped.')
        return None
    first_page = soup_from_state_and_page_number(state_code, starting_page)
    batch_size = min(
        max_pages_to_scrape - 1, first_page['total_pages'] - starting_page)
    print(f'pages to scrape this time including first page: {batch_size}')
    save_data_from_soup(first_page['soup'],
                        first_page['page_number'], state_code)
    if (max_pages_to_scrape == 1):
        return None
    for i in range(batch_size):
        time.sleep(3)  # trying to be a good citizen
        page = starting_page + i + 1
        soup_with_metadata = soup_from_state_and_page_number(state_code, page)
        save_data_from_soup(
            soup_with_metadata['soup'], soup_with_metadata['page_number'], state_code)
    # simulate emitting another event to start the next batch
    if (starting_page + batch_size < first_page['total_pages']):
        with open(f'event_output_{formatted_date}.json', "w") as f:
            f.write(json.dumps({
                'state_code': state_code,
                'start_with_page': starting_page + batch_size + 1
            }))
            f.close()


# a would-be handler for like a lambda taking in events would:
# 1. get the event to know what state & what page to start at
prev_job_output = json.load(open('event_input_airport_directory.json', 'r'))
formatted_date = datetime.today().strftime('%Y_%m_%d')
# 2. start scraping. The end of this function simulates emitting another event if there are more pages to scrape
max_pages_to_scrape = 10
scrape_it(prev_job_output['state_code'],
          prev_job_output['start_with_page'], max_pages_to_scrape)
