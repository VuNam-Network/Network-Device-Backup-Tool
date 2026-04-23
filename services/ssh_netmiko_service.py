from netmiko import  file_transfer
from utils.logger_manager import sys_logger


class SSHNetmikoService:
    @staticmethod
    def check_scp_server(client):
        command="show run | include scp"
        result = client.connection.send_command(command)
        if result=="ip scp server enable":
            return True
        else:
            return False
    @staticmethod
    def save_config(client):
        try:
            result= client.connection.save_config()
            success_keywords = ["OK"]
            is_success = any(word.lower() in result.lower() for word in success_keywords)
            return is_success
        except Exception as e:
            raise Exception(f"Cannot save configuration {str(e)}")

    @staticmethod
    def turn_on_scp_server(client):
        try:
            command="ip scp server enable"
            result = client.connection.send_config_set(command)
            if result:
                return True
        except Exception as e:
            raise Exception(f"Cannot turn on scp server {str(e)}")

    @staticmethod
    def check_file_size(client):
        try:
            command="dir system:/running-config"
            result = client.connection.send_command(command,use_textfsm=True)
            print(result)
            file_size = result[0].get("size")
            return int(file_size)
        except Exception as e:
            raise Exception(f"Cannot check file size {str(e)}")
    @staticmethod
    def backup_configuration(client,backup_path):
        try:
            result =file_transfer(client.connection,
                          source_file="running-config",
                          dest_file=backup_path,
                          file_system="system:",
                          direction="get",
                          overwrite_file=True,
                          )
            sys_logger.log("INFO",f"{backup_path}_{result}")
            is_success = result.get("file_verified")
            if is_success==True:
                sys_logger.log("INFO",f"Transfer file {backup_path} successful")
                return True
            else:
                return False
        except Exception as e:
            sys_logger.log("ERROR", f"{backup_path} Transfer file fail: {str(e)}")
            raise Exception(f"Transfer file fail: {str(e)}")
    @staticmethod
    def disconnect_ssh(client):
        try:
            client.connection.disconnect()
            return True
        except Exception as e:
            pass



























