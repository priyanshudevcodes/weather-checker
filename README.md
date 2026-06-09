# 🌤️ Weather Checker

A cinematic desktop weather app built with **Python** and **CustomTkinter**. Search any city or village and get live weather in a clean, mobile-style interface — with location autocomplete, weather-reactive colors, real-time data, and a dynamic sky background.

![Weather Checker Screenshot](screenshot.png)

> _Add a screenshot named `screenshot.png` to the repo so it shows up here._

## ✨ Features

- **Live weather data** — temperature, humidity, wind speed & direction, sky condition, and air quality (AQI), powered by the OpenWeatherMap API
- **Location autocomplete** — start typing a city and get instant suggestions with state & country, powered by the Geocoding API
- **Reliable lookup** — searches resolve to coordinates first, so even small villages are found correctly
- **Real daily high / low** — accurate min and max temperatures pulled from the forecast endpoint
- **Weather-reactive design** — the temperature color and condition badge shift with the weather
- **Live weather icons** — real condition icons (sun, clouds, rain…) fetched per search
- **Personalized greeting** — "Good Morning / Afternoon / Evening" with the current date
- **Cinematic UI** — a clean, mobile-style portrait layout with a sky background

## 🛠️ Built With

- **Python 3.14**
- **CustomTkinter** — modern UI framework for Tkinter
- **OpenWeatherMap API** — weather, geocoding, air quality, and forecast data
- **Pillow (PIL)** — image handling
- **Requests** — HTTP calls to the API

## 🚀 Getting Started

### 1. Clone the repository
    git clone https://github.com/priyanshudevcodes/weather-checker.git
    cd weather-checker

### 2. Install dependencies
    pip install -r requirements.txt

### 3. Add your API key
Get a free key from [OpenWeatherMap](https://openweathermap.org/api). Then copy the example config and add your key:

    copy config.example.py config.py

Open `config.py` and replace the placeholder:

    API_KEY = "your_openweathermap_key_here"

> Your real `config.py` is gitignored, so your key stays private.

### 4. Run the app
    python weather_app.py

## 📁 Project Structure

    weather-checker/
    ├── weather_app.py        # main application
    ├── config.example.py     # template for your API key
    ├── config.py             # your real key (gitignored)
    ├── requirements.txt      # dependencies
    ├── .gitignore
    └── cover_frame.png , main_frame_.png   # background & UI images

## 👤 Author

**Priyanshu**
- GitHub: [@priyanshudevcodes](https://github.com/priyanshudevcodes)

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

---

_Built as a hands-on project to learn Python, GUI development, and working with live APIs._
