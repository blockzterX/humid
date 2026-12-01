# Humid

Humid is a MicroPython application for Raspberry Pi Pico-style boards equipped with a DHT22 temperature and humidity sensor. It reads sensor data periodically, sends it to an HTTP API, and uses a status LED to indicate activity and connection errors.

## Features

- Reads temperature and humidity from a DHT22 sensor
- Supports Fahrenheit and Celsius temperature reporting
- Connects to Wi-Fi with retry and exponential backoff
- Logs in to an API and submits sensor readings with `PUT`
- Uses an on-board or external LED to show activity and errors
- Loads all device and API settings from JSON

## Project layout

```text
src/
├── main.py                 # Sensor loop and application entry point
├── comms/
│   ├── wifi.py             # Wi-Fi, authentication, and HTTP operations
│   └── comms_exception.py  # Wi-Fi connection exception
└── config/
    ├── app_template.json   # Configuration template
    ├── app.json            # Local device configuration
    └── appSchema.json      # JSON schema for app.json
```

## Requirements

- A MicroPython-compatible board with network support
- MicroPython firmware
- A DHT22 sensor
- A Wi-Fi network
- An HTTP API that provides login and sensor endpoints
- MicroPython modules: `machine`, `network`, `dht`, `time`, and `requests`

## Configuration

Copy `src/config/app_template.json` to `src/config/app.json`, then update the values:

| Setting | Description |
|---|---|
| `ssid` | Wi-Fi network name |
| `net_key` | Wi-Fi password |
| `uuid` | Unique identifier for the device |
| `api_proto` | API protocol, usually `http` or `https` |
| `api_host` | API hostname or IP address |
| `api_port` | API port |
| `api_path` | Sensor API path, such as `api/v1/temp_hum` |
| `api_user` | API login username |
| `api_pass` | API login password |
| `ip_type` | Sensor type; defaults to `TH_SENSOR` |
| `temp_scale` | `F` for Fahrenheit or `C` for Celsius |
| `status_led_pin` | LED pin name or GPIO number |
| `sensor_pin` | GPIO pin connected to the DHT22 data line |
| `requests_freq_in_minutes` | Delay between readings and submissions |
| `connect_max_tries` | Maximum Wi-Fi connection attempts |
| `connect_wait_factor` | Multiplier for the delay between connection attempts |

The example values in `app_template.json` are placeholders. `app.json` is local configuration and must not be committed with real credentials.

## API behavior

The application posts credentials to, obtains a Bearer token, and then sends readings to the API. The login endpoint is:

```text
POST {api_proto}://{api_host}:{api_port}/auth/qlogin
```

Utilizing a Bearer token, the application then sends readings to:

```text
PUT {api_proto}://{api_host}:{api_port}/{api_path}/{uuid}
```

The JSON payload has this shape:

```json
{
  "id": "device-uuid",
  "ipType": "TH_SENSOR",
  "temperature": 72.5,
  "humidity": 45
}
```

## Hardware and deployment

The DHT22 is initialized on `sensor_pin` and the status LED on `status_led_pin`. The LED blinks while an error is occurring: ten blink cycles indicate an error, and one longer toggle sequence indicates successful loop completion.

Copy the contents of `src/` to the MicroPython board so that `main.py` and `config/app.json` are in the board's working directory. Reset or restart the board to run the application.

## Notes

- `app.json` is currently listed as a repository file; keep real secrets out of source control and rotate credentials if they have been exposed.
- Wi-Fi connection waits grow exponentially using `connect_wait_factor`.
- Any authentication or sensor/API exception is printed to the MicroPython console and triggers the error LED sequence.

## TODO
- Add support for https, certificates, etc.
- Explain the led blink patterns in more detail.
- Tie used API endpoints to other repository code for testing and development.