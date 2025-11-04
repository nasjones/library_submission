import requests
import pandas as pd
import matplotlib.pyplot as plt
import os
from dotenv import load_dotenv

# load api credentials, and raise if it isn't present
load_dotenv()
APP_TOKEN = os.environ['app_token']
if not APP_TOKEN:
    raise ValueError("Missing app_token in environment variables.")

PAGE_SIZE = 20000
UNKNOWN = 'unknown'


def fetch_data():
    print("Fetching 311 data (This may take a moment!):")
    try:
        # url for no token: https://data.cityofnewyork.us/resource/erm2-nwe9.json
        # request the most recent 311 service requests, the count comes from PAGE_SIZE
        resp = requests.get(
            f"https://data.cityofnewyork.us/api/v3/views/erm2-nwe9/query.json?pageNumber=1&pageSize={PAGE_SIZE}&app_token={APP_TOKEN}", timeout=120)
        print("Data loaded successfully!")
        return resp.json()
    except Exception as e:
        print(
            f"An error occurred with the request: {e} \nPlease try again in a moment.")
        return None


def format_data(data):
    formatted_data = []
    for request in data:
        # extract only necessary fields from the request data
        # the get method sets missing values to None
        agency_name = request.get("agency_name", UNKNOWN)
        city = request.get("city", UNKNOWN)
        complaint_type = request.get("complaint_type", UNKNOWN)
        status = request.get("status", UNKNOWN)
        borough = request.get("borough", UNKNOWN)

        formatted_data.append({
            'agency_name': agency_name,
            'city': city,
            'complaint_type': complaint_type,
            'borough': borough,
            'status': status
        })
    return formatted_data


def plot_data(dataframe, data_title):
    dataframe.plot(kind='bar', figsize=(25, 15),
                   stacked=True, title=data_title)
    plt.tight_layout()
    plt.savefig(f'{data_title}.png')

    with open(f'{data_title}.csv', 'w') as f:
        f.write(dataframe.to_csv())


def main():
    service_data = fetch_data()
    if not service_data:
        return

    formatted_data = format_data(service_data)

    results_df = pd.DataFrame.from_records(formatted_data)

    # get the count of each agency_name present
    plot_data(results_df['agency_name'].value_counts(), 'complaint_by_agency')

    # create a dataframe of the count of complaint_type/borough combinations
    plot_data(pd.crosstab(
        results_df['complaint_type'], results_df['borough']), 'complaint_by_borough')

    # create a dataframe of the count of complaint_type/status combinations
    plot_data(pd.crosstab(
        results_df['complaint_type'], results_df['status']), 'complaint_status')


if __name__ == "__main__":
    main()
