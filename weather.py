
import requests

SEARCH = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER = "https://api.open-meteo.com/v1/forecast"
POSTAL = "https://cambo-postal.com/open-data"



def get_json(url, params):
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json()


def find_city(name):
    name = name.strip()

    if len(name) < 2:
        raise ValueError("Enter at least two characters.")

    data = get_json(SEARCH, {
        "name": name,
        "count": 1,
        "language": "en",
        "format": "json"
    })

    matches = data.get("results", [])

    if not matches:
        raise ValueError("City not found.")

    return matches[0]


def get_weather(city):
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "timezone": "auto"
    }

    return get_json(WEATHER, params)


def weather_description(code):
    descriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Heavy drizzle",
        61: "Light rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Snow",
        80: "Rain showers",
        81: "Moderate rain showers",
        82: "Heavy rain showers",
        95: "Thunderstorm",
        96: "Thunderstorm with hail",
        99: "Thunderstorm with hail"
    }

    return descriptions.get(code, "Unknown")


if __name__ == "__main__":
    city = find_city("Phnom Penh")
    data = get_weather(city)

    print(city["name"], city["country"])
    print(data["current"])
