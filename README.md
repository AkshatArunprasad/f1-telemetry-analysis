# F1 Telemetry Analysis Tool

A Streamlit app that compares the fastest laps of any two Formula 1 drivers in a session, using official timing and telemetry data from the [FastF1](https://github.com/theOehrly/Fast-F1) library.

Pick a season (2023–2025), a Grand Prix, a session (practice, qualifying, sprint or race) and two drivers, and the app shows where on the lap one driver gains or loses time against the other.

## What it shows

- **Speed trace:** both drivers' speed against distance around the lap, so braking points, minimum corner speeds and top speeds can be compared directly.
- **Time delta:** the cumulative gap between the two laps at every point on the track, shaded by which driver is ahead.
- **Track speed maps:** the circuit drawn from each car's position data and coloured by speed, side by side.

## Tech stack

Python · Streamlit · FastF1 · Matplotlib · NumPy

## Running it locally

```bash
git clone https://github.com/AkshatArunprasad/f1-telemetry-analysis.git
cd f1-telemetry-analysis
pip install -r requirements.txt
streamlit run app.py
```

Then open the local URL Streamlit prints. Enter driver abbreviations as three-letter codes (for example `VER`, `NOR`, `LEC`, `HAM`).

The first load of a session downloads its data from the F1 timing service, which can take a minute. FastF1 caches it in a local `f1_cache/` folder, so later loads are fast. The cache is excluded from the repository.

## How it works

1. `fastf1.get_session()` loads the chosen session's laps and telemetry.
2. Each driver's fastest lap is selected, and its car data is aligned by distance travelled.
3. `fastf1.utils.delta_time()` computes the running time gap between the two laps.
4. Position (X, Y) telemetry is plotted as a scatter coloured by speed to draw each track map.

## Possible next steps

- Add throttle, brake and gear traces alongside speed
- Compare a chosen lap number instead of only the fastest lap
- Mini-sector breakdown showing who is faster in each part of the track
- Dropdowns for drivers and Grand Prix names, filled from the loaded session
