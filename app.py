from flask import Flask, render_template_string, request
import requests

app = Flask(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Weather App</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #f1f5f9;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
        }
        .card {
            background: #ffffff;
            padding: 2rem;
            border-radius: 12px;
            box-shadow: 0 4px 14px rgba(0,0,0,0.1);
            width: 100%;
            max-width: 380px;
            text-align: center;
        }
        h1 { color: #0f172a; margin-top: 0; }
        input[type="text"] {
            width: 70%;
            padding: 0.6rem;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
            font-size: 1rem;
        }
        button {
            padding: 0.6rem 1rem;
            background: #0284c7;
            color: white;
            border: none;
            border-radius: 6px;
            font-size: 1rem;
            cursor: pointer;
        }
        button:hover { background: #0369a1; }
        .result {
            margin-top: 1.5rem;
            padding: 1rem;
            background: #f8fafc;
            border-radius: 8px;
            border: 1px solid #e2e8f0;
        }
        .temp { font-size: 2.5rem; font-weight: bold; color: #0284c7; margin: 0.5rem 0; }
        .error { color: #dc2626; margin-top: 1rem; }
    </style>
</head>
<body>
    <div class="card">
        <h1>Weather App</h1>
        <form method="GET" action="/">
            <input type="text" name="city" placeholder="Enter city (e.g. Hyderabad)" value="{{ city or '' }}" required>
            <button type="submit">Check</button>
        </form>

        {% if error %}
            <p class="error">{{ error }}</p>
        {% endif %}

        {% if weather %}
            <div class="result">
                <h2>{{ weather.location }}</h2>
                <div class="temp">{{ weather.temperature }} °C</div>
                <p><strong>Humidity:</strong> {{ weather.humidity }}%</p>
                <p><strong>Wind Speed:</strong> {{ weather.wind_speed }} km/h</p>
                <p style="font-size: 0.85rem; color: #64748b;">Updated: {{ weather.time }}</p>
            </div>
        {% endif %}
    </div>
</body>
</html>
"""

def get_weather(city: str):
    # 1. Convert city name to latitude & longitude
    geo_res = requests.get(
        GEOCODING_URL,
        params={"name": city, "count": 1, "language": "en"},
        timeout=10,
    )
    geo_res.raise_for_status()
    results = geo_res.json().get("results")
    if not results:
        return None, f"City '{city}' not found."

    place = results[0]
    lat = place["latitude"]
    lon = place["longitude"]
    location_name = f"{place['name']}, {place.get('country', '')}".strip(", ")

    # 2. Fetch current weather
    weather_res = requests.get(
        FORECAST_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            "timezone": "auto",
        },
        timeout=10,
    )
    weather_res.raise_for_status()
    current = weather_res.json().get("current", {})

    return {
        "location": location_name,
        "temperature": current.get("temperature_2m"),
        "humidity": current.get("relative_humidity_2m"),
        "wind_speed": current.get("wind_speed_10m"),
        "time": current.get("time"),
    }, None


@app.route("/", methods=["GET"])
def index():
    city = request.args.get("city", "").strip()
    weather = None
    error = None

    if city:
        try:
            weather, error = get_weather(city)
        except requests.RequestException as exc:
            error = f"Unable to fetch weather data: {exc}"

    return render_template_string(HTML_TEMPLATE, city=city, weather=weather, error=error)


if __name__ == "__main__":
    # Bind to 0.0.0.0 so the app is reachable outside the container
    app.run(host="0.0.0.0", port=5000, debug=False)





