import httpx
import asyncio
from pydantic import BaseModel
import pandas as pd

class location(BaseModel):
    """Attributes for basemodel
    Attributes:
        latitude: latitude of place. >0 => N, < 0 => S
        longitude: < 0 => W, > 0 => E
    """
    latitude: float
    longitude: float

request_url = "https://api.open-meteo.com/v1/forecast"

async def fetch_weather(coordinates: location, client:httpx.AsyncClient):
    """
    Fetch weather data from openmeteo

    Args:
        place_list: coordinates of the place
        client: httpx client
    """
    params_to_fetch = {
        "latitude": coordinates.latitude,
        "longitude": coordinates.longitude,
        "current_weather": True,
        "timezone": "auto"
    }

    try:
        response = await client.get(url=request_url, params=params_to_fetch)
        response.raise_for_status() # Check for HTTP errors

        data = response.json()
        return data

    except:
        print("Error fetching data")
        return 0

async def main():
    """Wrapper for using the async client"""
    # gather weather info for more than two places
    loc1 = location(latitude=12.9716, longitude=77.5946) # weather info for bangalore
    loc2 = location(latitude=12.2958, longitude=76.6394) # weather info for Mysore

    # initiate the weather client
    async with httpx.AsyncClient() as client:
        tasks = [fetch_weather(loc1, client), fetch_weather(loc2, client)]
        weather_info = await asyncio.gather(*tasks)
    
    # print(weather_info)
    # convert to dataframe
    rows = []
    for info in weather_info:
        row = {"latitude": info["latitude"],
               "longitude": info["longitude"],
               "elevation": info["elevation"],
               "temperature": info["current_weather"]["temperature"],
               "is_day": info["current_weather"]["is_day"]}
        rows.append(row)

    df = pd.DataFrame(rows)    
    print(df)

    
if __name__ == "__main__":
    asyncio.run(main()) # call main function

    

