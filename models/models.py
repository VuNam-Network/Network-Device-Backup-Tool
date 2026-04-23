import os
from PyQt6.QtCore import QObject, pyqtSignal

class DeviceModel(QObject):
    status_changed = pyqtSignal(str)
    def __init__(self, hostname, host, username=None,password=None,enable_password=None,device_type=None,base_log_dir="logs/sessions"):
        super().__init__()
        self.device_type = device_type
        self.hostname = hostname
        self.host = host
        self.username = username
        self.password = password
        self.secret = enable_password
        self._status="Ready"
        self.port="22"
        if not os.path.exists(base_log_dir):
            os.makedirs(base_log_dir)
        self.session_log = os.path.join(base_log_dir,f"{hostname}_{host}.log")

    @property
    def status(self):
        return self._status
    @status.setter
    def status(self, status):
        self._status = status
        self.status_changed.emit(status)

    def get_netmiko_params(self):
        return {
            "device_type": self.device_type,
            "host": self.host,
            "username": self.username,
            "password": self.password,
            "secret": self.secret,
            "session_log": self.session_log
        }


