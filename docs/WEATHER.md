# Weather integration

## Manual location (confirmed owner requirement)

The initial city is **Miami, Florida, USA**. The source of truth is [the tracked location file](../config/hypr/session/rice-ubuntu-1-weather.toml):

```toml
city = "Miami, Florida"
latitude = 25.7617
longitude = -80.1918
```

Coordinates represent the city, not the laptop or a street address. Change the label and both coordinates together through a reviewed repository change, then pull/apply. Never infer a location from IP, GPS, timezone, Wi-Fi, browser, or VPN; never silently switch locations. The selected weather location does not change the system clock/timezone. The lock-screen units remain Celsius.

## Provider and display

Open-Meteo's public noncommercial Forecast API provides modeled current temperature, WMO weather code, and day/night. No account, API key, SDK or new package is required. The widget maps these codes to short English labels and weather symbols, rounds Celsius to a whole degree, and shows only the manually configured city just below it. Per owner preference, the lock screen does not display the provider name; attribution remains in this documentation and the provider is identified in the status command. The weather row stays below the date and above the profile picture. Example only: `⛅ 26°C · Partly cloudy`.

- Provider: https://open-meteo.com/
- API reference: https://open-meteo.com/en/docs
- Weather data by Open-Meteo.com, licensed under https://creativecommons.org/licenses/by/4.0/ (CC BY 4.0). Temperature is rounded and weather codes are mapped to icons/short labels.
- Personal/noncommercial use only on the free endpoint. Requests use HTTPS and include the selected city coordinates and a generic project user agent; the provider can see the connection's IP. No account, device identifier or actual location is sent by the project. Normal configured network proxies may apply.

## Refresh and offline behavior

A small Python standard-library worker starts after successful apply and on future Hyprland logins (exec-once). No root, systemd service, package install or idle-policy change. One worker per Hyprland instance; each minute it checks whether the instance and managed files still exist, then runs the current deployed helper to refresh only when due. Requests normally occur approximately every 15 minutes, with a 5-minute retry floor after failures. The age is measured from the older of the model timestamp and cache fetch, so a slightly old model reading can cause an earlier refresh. The request uses an 8-second socket timeout; worker subprocesses have a 20-second overall limit. No redirects. All fields and units are validated before replacing the cache atomically.

Cache: `$XDG_CACHE_HOME/rice-ubuntu-1/weather-v1.json` (default `~/.cache/rice-ubuntu-1/weather-v1.json`), plus a private attempt record and refresh lock. They are local generated data, not managed config or Git assets. Both lock-screen weather labels read only local state; network failure cannot delay PAM or session locking. A valid last reading remains visible with a Cached marker after 30 minutes; after 6 hours, or with invalid data/no cache, it reads Weather unavailable. Changing the manual location invalidates display of the old city immediately. Rollback removes the new managed helper/config and autostart if the snapshot predates them; worker exits on its next minute check (an already in-flight refresh can finish), leaving harmless private cache data. If the worker is absent after restoring a weather-enabled snapshot, log in again or start the worker manually.

## Commands

After the normal pull/apply, check the deployed helper without network:

```bash
python3 ~/.config/hypr/rice-ubuntu-1-weather.py status
```

Force one refresh for testing (uses the network; may fail if offline or a refresh is already running):

```bash
python3 ~/.config/hypr/rice-ubuntu-1-weather.py refresh
```

The lock-screen labels refresh from cache every minute. If the worker failed to start, use:

```bash
hyprctl dispatch exec "python3 $HOME/.config/hypr/rice-ubuntu-1-weather.py worker"
```

Adjust paths if XDG_CONFIG_HOME is customized. The usual apply command starts it automatically. Run the offline tests with `python3 tests/weather.py`. No live provider or laptop acceptance is implied by the tests.
