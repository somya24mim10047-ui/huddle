
import asyncio
import json
import os
from pathlib import Path

from mcp import ClientSession
from mcp.client.stdio import (
    stdio_client,
    StdioServerParameters
)


FALLBACK_FILE = Path(__file__).with_name(
    "fallback_restaurants.json"
)


# --------------------------------------------------
# LOCATION CONFIGURATION
# --------------------------------------------------

def get_location_details(address):

    address_key = address.strip().lower()

    if address_key == "vit bhopal main gate":
        return {
            "latitude": 23.07551,
            "longitude": 76.84978,
            "query": "restaurants near VIT Bhopal University"
        }

    elif address_key in [
        "vijay nagar indore",
        "vijay nagar, indore",
        "vijay nagar, indore, madhya pradesh, india"
    ]:
        return {
            "latitude": 22.75134,
            "longitude": 75.89427,
            "query": "restaurants near Vijay Nagar Square, Indore"
        }

    return None


# --------------------------------------------------
# FALLBACK RESTAURANTS
# --------------------------------------------------

def load_fallback_restaurants():

    try:
        with open(
            FALLBACK_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            fallback_data = json.load(file)

        restaurants = fallback_data.get(
            "restaurants",
            []
        )

        for restaurant in restaurants:
            restaurant["source"] = "manual_fallback"
            restaurant["availability"] = "unknown"

        return restaurants

    except (
        FileNotFoundError,
        json.JSONDecodeError
    ):

        print("Fallback file is missing or invalid.")
        return []


# --------------------------------------------------
# EXTRACT RESTAURANTS FROM MCP RESPONSE
# --------------------------------------------------

def extract_restaurants(data):

    """
    Extract restaurant records from different possible
    Swiggy MCP response structures.
    """

    if isinstance(data, list):

        if data and all(
            isinstance(item, dict)
            for item in data
        ):

            if any(
                key in item
                for item in data
                for key in [
                    "name",
                    "restaurantName",
                    "restaurant_name"
                ]
            ):
                return data

        for item in data:

            found = extract_restaurants(item)

            if found:
                return found

    elif isinstance(data, dict):

        possible_keys = [
            "restaurants",
            "results",
            "items",
            "data",
            "cards",
            "restaurantList"
        ]

        for key in possible_keys:

            if key in data:

                found = extract_restaurants(
                    data[key]
                )

                if found:
                    return found

        # Check nested objects
        for value in data.values():

            if isinstance(value, (dict, list)):

                found = extract_restaurants(value)

                if found:
                    return found

    elif isinstance(data, str):

        try:
            parsed = json.loads(data)

            return extract_restaurants(parsed)

        except json.JSONDecodeError:
            return []

    return []


def get_restaurants_from_result(result):

    # First try structured MCP data
    structured_data = getattr(
        result,
        "structured_content",
        None
    )

    restaurants = extract_restaurants(
        structured_data
    )

    if restaurants:
        return restaurants

    # Then inspect text content
    for content_item in getattr(
        result,
        "content",
        []
    ) or []:

        text_content = getattr(
            content_item,
            "text",
            None
        )

        if text_content:

            restaurants = extract_restaurants(
                text_content
            )

            if restaurants:
                return restaurants

    return []


# --------------------------------------------------
# SWIGGY MCP SEARCH
# --------------------------------------------------

async def get_restaurants(address):

    location = get_location_details(address)

    if location is None:

        print(
            "Address is not configured:",
            address
        )

        return []

    latitude = location["latitude"]
    longitude = location["longitude"]
    search_query = location["query"]

    # ----------------------------------------------
    # MCP SERVER CONFIGURATION
    # ----------------------------------------------

    if os.name == "nt":

        server_params = StdioServerParameters(
            command="cmd",
            args=[
                "/c",
                "npx",
                "-y",
                "mcp-remote",
                "https://mcp.swiggy.com/food"
            ]
        )

    else:

        server_params = StdioServerParameters(
            command="npx",
            args=[
                "-y",
                "mcp-remote",
                "https://mcp.swiggy.com/food"
            ]
        )

    # ----------------------------------------------
    # CONNECT TO SWIGGY MCP
    # ----------------------------------------------

    try:

        print("\nConnecting to Swiggy MCP...")

        async with stdio_client(
            server_params
        ) as (
            read_stream,
            write_stream
        ):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                print(
                    "Connected successfully to Swiggy!"
                )

                result = await session.call_tool(
                    "search_restaurants",
                    {
                        "latitude": latitude,
                        "longitude": longitude,
                        "query": search_query
                    }
                )

                # ----------------------------------
                # DEBUG INFORMATION
                # ----------------------------------

                print(
                    "\n========== SWIGGY DEBUG =========="
                )

                print(
                    "STRUCTURED CONTENT:",
                    repr(
                        getattr(
                            result,
                            "structured_content",
                            None
                        )
                    )
                )

                print(
                    "CONTENT:",
                    repr(
                        getattr(
                            result,
                            "content",
                            None
                        )
                    )
                )

                is_error = getattr(
                    result,
                    "isError",
                    getattr(
                        result,
                        "is_error",
                        False
                    )
                )

                print("TOOL ERROR:", is_error)

                print(
                    "=================================\n"
                )

                if is_error:

                    raise RuntimeError(
                        "Swiggy MCP reported a tool error."
                    )

                # ----------------------------------
                # EXTRACT RESTAURANTS
                # ----------------------------------

                restaurants = get_restaurants_from_result(
                    result
                )

                if restaurants:

                    print(
                        "Live Swiggy restaurants found:",
                        len(restaurants)
                    )

                    for restaurant in restaurants:

                        restaurant["source"] = "swiggy_live"

                        restaurant["availability"] = (
                            "returned_by_search"
                        )

                    return restaurants

                print(
                    "MCP search completed, but no restaurant "
                    "records were extracted."
                )

    except Exception as error:

        print(
            "Swiggy MCP search failed:",
            repr(error)
        )

    # ----------------------------------------------
    # MANUAL FALLBACK
    # ----------------------------------------------

    print("Trying manual fallback data...")

    fallback_restaurants = load_fallback_restaurants()

    if fallback_restaurants:

        print(
            "Manual fallback restaurants found:",
            len(fallback_restaurants)
        )

    else:

        print(
            "No manually collected restaurants available."
        )

    return fallback_restaurants


# --------------------------------------------------
# DIRECT TEST
# --------------------------------------------------

if __name__ == "__main__":

    restaurants = asyncio.run(
        get_restaurants("Vijay Nagar Indore")
    )

    print("\nFinal restaurant results:")

    print(
        json.dumps(
            restaurants,
            indent=4,
            ensure_ascii=False,
            default=str
        )
    )
