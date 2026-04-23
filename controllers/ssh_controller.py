import os
from concurrent.futures import ThreadPoolExecutor
import threading
from utils.logger_manager import sys_logger
from services.ssh_netmiko_client import SSHNetmikoClient
from services.ssh_netmiko_service import SSHNetmikoService


class SSHController:
    def __init__(self,view):
        self.view = view
        self._stop_event = threading.Event()

    def run_workflow(self, device_list,max_threads):
        self._stop_event.clear()
        sys_logger.log("INFO",f"Start to backup device ")
        threading.Thread(
            target=self._start_pool,
            args=(device_list,max_threads),
            daemon=True
        ).start()

    def stop_workflow(self):
        self._stop_event.set()

    def _start_pool(self,device_list, max_threads):
        with ThreadPoolExecutor(max_workers=max_threads) as executor:
            for device in device_list:
                executor.submit(self._execute_device_logic,device)

    def _execute_device_logic(self,device):
        if self._stop_event.is_set():
            self._notify(device,"Stop","INFO")
            return
        self.view.update_table_status(device,"processing..")
        device_name = f"{device.hostname}({device.host})"
        sys_logger.log("INFO",f"Start to backup device {device_name}")
        try:
            self.handle_backup(device)
        except Exception as e:
            sys_logger.log("ERROR",str(e))

    def handle_backup(self,device):
        ssh_netmiko_client = None
        try:
            self._notify(device, "Try to connect device", "INFO")
            params=device.get_netmiko_params()
            ssh_netmiko_client=SSHNetmikoClient(params)
            ssh_netmiko_client.connect()
            self._notify(device,"Connected","INFO")


            write_config= SSHNetmikoService.save_config(ssh_netmiko_client)
            if write_config== False:
                self._handle_fail(device,"Cannot save configuration","ERROR")
                return
            self._notify(device,"Write configuration successfully","INFO")

            check_scp_server =SSHNetmikoService.check_scp_server(ssh_netmiko_client)
            if check_scp_server == False:
                turn_on_scp=SSHNetmikoService.turn_on_scp_server(ssh_netmiko_client)
                if turn_on_scp==False:
                    self._handle_fail(device,"Cannot turn on SCP server","ERROR")
                    return
            self._notify(device,"SCP server is on","INFO")

            remote_file_size = SSHNetmikoService.check_file_size(ssh_netmiko_client)
            if not remote_file_size or remote_file_size == 0:
                self._handle_fail(device,"Cannot check remote file size","ERROR")
                return
            self._notify(device,"Check file size successful","INFO")

            backup=SSHNetmikoService.backup_configuration(ssh_netmiko_client,device.backup_path)

            if backup == True:
                compare_file_size=self.compare_file_size(remote_file_size,device.backup_path)
                if compare_file_size == True:
                    device.status="Backup successful"
                    self._notify(device,"Backup successful",log_level="INFO")
                    return
                else:
                    self._handle_fail(device,"Remote file size and backup file size is different, please check","ERROR")
            else:
                self._handle_fail(device,"Backup failed","ERROR")

        except Exception as e:
            self.view.update_table_status(device, f"Backup failed {str(e)}")
            sys_logger.log("ERROR",f"{device.hostname}({device.host}) Backup failed: {str(e)}")
        finally:
            if ssh_netmiko_client is not None:
                SSHNetmikoService.disconnect_ssh(ssh_netmiko_client)


    def _notify(self,device,message,log_level=None):
        self.view.update_table_status(device, message)
        if log_level:
            sys_logger.log(log_level, f"{device.hostname}({device.host})  {message}")

    def _handle_fail(self,device,message,log_level=None):
        device.status=f"Fail: {message}"
        self._notify(device,message,log_level)
        return

    def compare_file_size(self,remote_file_size,backup_path):
        if os.path.exists(backup_path):
            local_file_size = os.path.getsize(backup_path)
            print(local_file_size,remote_file_size)
            if local_file_size == remote_file_size:
                return True
            else:
                return False

