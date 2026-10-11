import json
from machine import (Pin)
from time import (sleep)
import dht
from comms import wifi
import sys

with open('config/app.json') as app_json:
    app_config = json.loads(app_json.read())
app_json.close()

print(sys.implementation)
print("READ: {}", app_config)
# WiFi(self, ssid, host_key, uuid, brd_host, brd_port, api_proto, api_host, api_port, api_sensors_path):
net = wifi.WiFi(app_config['ssid'], app_config['net_key'], app_config['uuid'],
                app_config['api_proto'], app_config['api_host'], app_config['api_port'], app_config['api_path'],
                app_config['connect_max_tries'], app_config['connect_wait_factor']
                )

print("Using Sensor Pin:     ", app_config['sensor_pin'])
sensor = dht.DHT22(app_config['sensor_pin'])  # GPIO0nn not the pin # on the board

print("Using LED Status Pin: ", app_config['status_led_pin'])
led = Pin(app_config['status_led_pin'], Pin.OUT)  # 28
had_error = False

def error_blink():
    led.off()
    for _ in range(10):
        led.toggle()
        sleep(1)
        led.toggle()
    led.off()


led.off()
while True:
    sensor.measure()
    temp = sensor.temperature()
    temp = (temp * 9 / 5) + 32 if app_config['temp_scale'] == "F" else temp   # (F) Fahrenheit or (C) Celsius
    hum = sensor.humidity()

    data = {"id": app_config['uuid'], "ipType": app_config['ip_type'], "temperature": temp, "humidity": hum}
    print(data)

    led.toggle()
    try:
        net.connect()

        token = net.login(app_config['api_user'], app_config['api_pass'])
        net.put(data, token)
        net.disconnect()
    except Exception as e:
        print('ERROR: {}'.format(e))
        had_error = True
        pass

    if had_error:
        had_error = False
        error_blink()
    else:
        led.toggle()

    print("Temperature: {} {}   Humidity: {}% ".format(temp, app_config['temp_scale'], hum))

    sleep(app_config['requests_freq_in_minutes'] * 60)
