def data_from_soup_table(table_soup):
    prettified_headers = []
    data_rows = []
    for table_row in table_soup.find_all('tr'):
        row_tds = []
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
                    row_tds.append(td_value) if len(
                        text_with_links) == 0 else row_tds.append(text_with_links)
        # skip appending the header row
        if (len(row_tds) > 0):
            data_rows.append(row_tds)
    return [dict(zip(prettified_headers, row)) for row in data_rows]