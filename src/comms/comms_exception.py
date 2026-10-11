class WiFiConnectError(RuntimeError):
    def __init__(self, message, ssid, attempts):
        super().__init__(message)
        self.ssid = ssid
        self.attempts = attempts

    def __str__(self):
        return 'Failed to connect to {} after {} attempts'.format(self.ssid, self.attempts)

