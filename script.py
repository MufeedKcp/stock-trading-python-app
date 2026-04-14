import requests
import os
import pandas as pd
from dotenv import load_dotenv
load_dotenv()
import logging

logging.basicConfig(filename='log.log', level=logging.DEBUG, format='%(asctime)s %(filename)s %(levelname)s %(message)s %(name)s ')




def run_stock_job():

    API_KEY = os.getenv("MASSIVE_API_KEY")
    LIMIT = 1000
    tickers = []
    
    url = f"https://api.massive.com/v3/reference/tickers?market=stocks&active=true&order=asc&limit={LIMIT}&sort=ticker&apiKey={API_KEY}"
    response = requests.get(url)
    data = response.json()

    for token in data['results']:
        print(data['next_url'])
        tickers.append(token)

    logging.info(f"Successfully loaded the first {len(tickers)} data")
    print(f"Data loaded into tickers")
    print(data.keys())

    while 'next_url' in data:
        print("Requesting next tokens: ", data['next_url'])
        logging.info(f"Requesting next tokens: {data['next_url']}")

        try:
            response = requests.get(data['next_url'] + f'&apiKey={API_KEY}')
            data = response.json()
            print(data)

            try:
                if response.status_code == 200:
                    for ticker in data['results']:
                        tickers.append(ticker)
                    print(f"{len(tickers)} Data loaded successfully")
                    logging.info(f"Successfully loaded {len(tickers)} data")

                elif response.status_code == 429:
                    logging.error(f'429 Too Many Requests: Rate limit exceeded.')
                    print(f'429 Too Many Requests: Rate limit exceeded.')
                    break

            except Exception as e:
                print('Open logh file for more info')
                logging.error(f"ERROR: {e}")
                
        except requests.exceptions.RequestException as e:
            logging.error(e)
            print("ERROR OCCURED: Look log for more info")
            break

    print(len(tickers))
    logging.info(f'Total Data Loaded: {len(tickers)}')

    try:
        logging.info(f"Loading {len(tickers)} into csv........")
        df = pd.DataFrame(tickers)
        df.to_csv('massive_crypto_data.csv')
        logging.info(f"Sucessfully Loaded {len(tickers)} into csv file")
        
    except Exception as e:
        logging.error(e)
    
    return tickers
