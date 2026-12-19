
from flask import Flask, render_template, request
from postal import search_postal
import requests

app = Flask(__name__)

SEARCH_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def find_city(name):
    response = requests.get(
        SEARCH_URL,
        params={
            "name": name,
            "count": 1,
            "language": "en",
            "format": "json"
        },
        timeout=15
    )
    response.raise_for_status()

    data = response.json()

    if not data.get("results"):
        return None

    return data["results"][0]


def get_weather(city):
    response = requests.get(
        WEATHER_URL,
        params={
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
        },
        timeout=15
    )

    response.raise_for_status()
    return response.json()


def weather_description(code):
    descriptions = {
        0: "Clear sky ☀️",
        1: "Mainly clear 🌤️",
        2: "Partly cloudy ⛅",
        3: "Overcast ☁️",
        45: "Foggy 🌫️",
        48: "Depositing rime fog 🌫️",
        51: "Light drizzle 🌦️",
        53: "Moderate drizzle 🌦️",
        55: "Dense drizzle 🌧️",
        61: "Slight rain 🌧️",
        63: "Moderate rain 🌧️",
        65: "Heavy rain 🌧️",
        71: "Slight snow ❄️",
        80: "Rain showers 🌦️",
        81: "Moderate rain showers 🌧️",
        82: "Violent rain showers ⛈️",
        95: "Thunderstorm ⛈️",
        96: "Thunderstorm with hail ⛈️",
        99: "Severe thunderstorm ⛈️"
    }

    return descriptions.get(code, "Unknown weather")


@app.route("/", methods=["GET", "POST"])
def home():

    results = []
    error = None
    query = ""

    city = None
    weather = None
    weather_error = None
    weather_query = ""

    if request.method == "POST":

        action = request.form.get("action")

        # Postal search
        if action == "postal":

            query = request.form.get("query", "").strip()

            try:
                results = search_postal(query)

                if not results:
                    error = "No matching locations found."

            except (ValueError, RuntimeError, requests.RequestException, OSError) as e:
                error = str(e)

        # Weather search
        elif action == "weather":

            weather_query = request.form.get(
                "weather_city", ""
            ).strip()

            try:
                if len(weather_query) < 2:
                    raise ValueError("Enter at least two characters.")

                city = find_city(weather_query)

                if not city:
                    raise ValueError("City not found.")

                weather = get_weather(city)

                current = weather["current"]

                weather["description"] = weather_description(
                    current["weather_code"]
                )

            except (ValueError, requests.RequestException, KeyError) as e:
                weather_error = str(e)

    return render_template(
        "index.html",
        results=results,
        error=error,
        query=query,
        city=city,
        weather=weather,
        weather_error=weather_error,
        weather_query=weather_query
    )


if __name__ == "__main__":
    app.run(debug=True)
