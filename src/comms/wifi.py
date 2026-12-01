import json
import network
import requests
from time import sleep

from comms.comms_exception import WiFiConnectError


class WiFi:
    HEADERS = {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "Picofuente/1.0"}

    def __init__(self, ssid, host_key, uuid, api_proto, api_host, api_port, api_sensors_path, connect_max_tries, connect_wait_factor):
        self._ssid = ssid
        self._host_key = host_key
        self._wlan = network.WLAN(network.STA_IF)
        self._uuid = uuid
        self._api_proto = api_proto
        self._api_host = api_host
        self._api_port = api_port
        self._api_sensors_path = api_sensors_path
        self._connect_max_tries = connect_max_tries
        self._connect_wait_factor = connect_wait_factor

    def connect(self):
        self._wlan.active(True)
        print('WiFi initialized: {}'.format(self._wlan))
        self._wlan.connect(self._ssid, self._host_key)

        cnt = 1
        wait_secs = 1
        # cnt_thresh = 5
        while not self._wlan.isconnected() and cnt < self._connect_max_tries:
            print('{} of {}: Waiting for connection({})... '.format(cnt, self._connect_max_tries, wait_secs))
            cnt += 1
            sleep(wait_secs)
            wait_secs *= self._connect_wait_factor

        if not self._wlan.isconnected():
            print('Not connected to {}'.format(self._wlan.ifconfig()[0]))
            self.disconnect()
            raise WiFiConnectError('WiFi connection failed', self._ssid, self._connect_max_tries)

        print('connected to {}'.format(self._wlan.ifconfig()[0]))

    def disconnect(self):
        if self._wlan.isconnected():
            self._wlan.disconnect()

    def login(self, api_user, api_pass):
        if not self._wlan.isconnected():
            print('Not connected to {}'.format(self._wlan.ifconfig()[0]))
            return ""

        try:
            print('Logging in...')
            url = self.mk_auth_url()
            print('LOGIN: URL: {}'.format(url))
            r = requests.post(url, json={'username': api_user, 'password': api_pass})
            print('LOGIN: {}'.format(r.text))
            # print('LOGIN: JSON=', r.json())
        except Exception as e:
            print('ERROR: {}'.format(e))
            return ""
        return r.json()['token']

    def put(self, json_data, token=None):
        print('PUT MSG: {} have token? {}'.format(json.dumps(json_data), token is not None))
        if not self._wlan.isconnected():
            print('Not connected to {}'.format(self._wlan.ifconfig()[0]))
            return
        print('Connected to {}'.format(self._wlan.ifconfig()[0]))

        try:
            print('PUTTING....')
            if token is not None:
                self.HEADERS['Authorization'] = 'Bearer {}'.format(token)

            print('HEADERS: {}'.format(self.HEADERS))
            url = self.mk_url()
            print('URL: {}'.format(url))

            response = requests.put(url, json=json_data, headers=self.HEADERS)
            print('RESPONSE: {}'.format(response.text))
            print('PUT: {}::{}'.format(response.status_code, response.text))
        except Exception as e:
            print('ERROR: {}'.format(e))

    def mk_url(self):
        return '{}://{}:{}/{}/{}'.format(self._api_proto, self._api_host, self._api_port, self._api_sensors_path, self._uuid)
    def mk_auth_url(self):
        return '{}://{}:{}/auth/qlogin'.format(self._api_proto, self._api_host, self._api_port)