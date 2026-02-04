#!/usr/bin/env python
# coding: utf-8

import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm
import click

dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64"
}

parse_dates = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
]



def ingest_data(url: str, engine, target_table: str, chunksize: int = 100000, ) -> pd.DataFrame:
    # Read the CSV file in chunks instead of loading everything into memory
    df_iter = pd.read_csv(
        url,
        dtype=dtype,
        parse_dates=parse_dates,
        iterator=True,
        chunksize=chunksize
    )

    # Get the first chunk from the iterator
    first_chunk = next(df_iter)

    # Create the database table using the column structure only (no data yet)
    first_chunk.head(0).to_sql(
        name=target_table,
        con=engine,
        if_exists="replace"
    )
    print(f"Table {target_table} created")

    # Insert the first chunk of data into the database
    first_chunk.to_sql(
        name=target_table,
        con=engine,
        if_exists="append"
    )
    print(f"Inserted first chunk: {len(first_chunk)}")

    # Insert the remaining chunks of data into the database
    for df_chunk in tqdm(df_iter):
        df_chunk.to_sql(
            name=target_table,
            con=engine,
            if_exists="append"
        )
        print(f"Inserted chunk: {len(df_chunk)}")

    print(f'done ingesting to {target_table}')


# Setup CLI using Click
@click.command()           # Defines this function as a command-line interface (CLI) command
@click.option('--pg-user', default='root',      show_default=True, help='Postgres user')
@click.option('--pg-pass', default='root',      show_default=True, help='Postgres password')
@click.option('--pg-host', default='localhost', show_default=True, help='Postgres host')
@click.option('--pg-port', default='5432',      show_default=True, help='Postgres port')
@click.option('--pg-db',   default='ny_taxi',   show_default=True, help='Postgres database')
@click.option('--year',    default=2021,        show_default=True, type=int, help='Year of dataset')
@click.option('--month',   default=1,           show_default=True, type=int, help='Month of dataset')
@click.option('--chunksize', default=100000,    show_default=True, type=int, help='CSV chunksize')
@click.option('--target-table', default='yellow_taxi_data', show_default=True, help='Target DB table')

def main(pg_user, pg_pass, pg_host, pg_port, pg_db, year, month, chunksize, target_table):
    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')
    url_prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow'

    url = f'{url_prefix}/yellow_tripdata_{year:04d}-{month:02d}.csv.gz'

    ingest_data(
        url=url,
        engine=engine,
        target_table=target_table,
        chunksize=chunksize,
    )

# This checks if the script is being run directly (as opposed to being imported as a module)
# If you ran it directly,    __name__ would be '__main__'
# If you imported it as a module,  __name__ would be 'pipeline.ingest_data'
if __name__ == '__main__':
    main()

