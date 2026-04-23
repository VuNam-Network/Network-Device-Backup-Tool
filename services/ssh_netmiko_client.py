from netmiko import ConnectHandler
import os
from netmiko import  NetmikoAuthenticationException, NetmikoTimeoutException,session_log

class SSHNetmikoClient:
    def __init__(self,device_netmiko_params):
        self.device_netmiko_params = device_netmiko_params
        self.connection = None
    def connect(self):
            log_path=self.device_netmiko_params.get("session_log")
            if log_path:
                log_dir = os.path.dirname(log_path)
                if log_dir and not os.path.exists(log_dir):
                    os.makedirs(log_dir)
            try:
                self.connection = ConnectHandler(**self.device_netmiko_params)
                self.connection.enable()
            except NetmikoAuthenticationException:
                raise Exception("Authentication failed")
            except NetmikoTimeoutException:
                raise Exception("Connection timed out")


    def send_command(self,command):
        return self.connection.send_command(command)
    def send_config_commands(self,config_list):
        return self.connection.send_config_commands(config_list)
    def disconnect(self):
        if self.connection:
            self.connection.close()