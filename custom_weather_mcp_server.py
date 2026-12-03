
import os
import requests

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("Weather Server")

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

BASE_URL = "https://api.openweathermap.org/data/2.5"


def check_api_key():
    if not OPENWEATHER_API_KEY:
        raise ValueError("OPENWEATHER_API_KEY not found in .env")


@mcp.tool()
def get_current_weather(city: str):
    """Get current weather details for a city."""

    check_api_key()

    try:
        response = requests.get(
            f"{BASE_URL}/weather",
            params={
                "q": city,
                "appid": OPENWEATHER_API_KEY,
                "units": "metric"
            },
            timeout=15
        )

        data = response.json()

        if response.status_code != 200:
            return {
                "error": data.get("message", "Weather request failed"),
                "status_code": response.status_code
            }

        return {
            "city": data["name"],
            "temperature_c": data["main"]["temp"],
            "feels_like_c": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "condition": data["weather"][0]["description"],
            "wind_speed": data["wind"]["speed"]
        }

    except requests.RequestException as e:
        return {"error": str(e)}


@mcp.tool()
def get_forecast(city: str):
    """Get the next five forecast entries for a city."""

    check_api_key()

    try:
        response = requests.get(
            f"{BASE_URL}/forecast",
            params={
                "q": city,
                "appid": OPENWEATHER_API_KEY,
                "units": "metric"
            },
            timeout=15
        )

        data = response.json()

        if response.status_code != 200:
            return {
                "error": data.get("message", "Forecast request failed"),
                "status_code": response.status_code
            }

        forecast = []

        for item in data["list"][:5]:
            forecast.append({
                "datetime": item["dt_txt"],
                "temperature": item["main"]["temp"],
                "weather": item["weather"][0]["description"]
            })

        return {
            "city": data["city"]["name"],
            "forecast": forecast
        }

    except requests.RequestException as e:
        return {"error": str(e)}


if __name__ == "__main__":
    mcp.settings.host = "0.0.0.0"
    mcp.settings.port = 8002

    mcp.settings.transport_security.allowed_hosts = [
        "weather:8002",
        "localhost:8002",
        "127.0.0.1:8002",
    ]

    mcp.run(transport="streamable-http")
