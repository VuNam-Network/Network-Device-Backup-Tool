import logging
import os

class SystemLogger:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SystemLogger,cls).__new__(cls)
            cls._instance._setup_logger()
        return cls._instance
    def _setup_logger(self):
        self.logger = logging.getLogger("BackupConfigurationApp")
        self.logger.setLevel(logging.INFO)
        if not os.path.exists("logs"):
            os.makedirs("logs")
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - [%(device)s] - %(message)s')
        file_handler = logging.FileHandler("logs/system.log",encoding="utf-8")
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

    def log(self,level,message,device="SYSTEM"):
        context = {"device":device}
        if level.upper() == "INFO":
            self.logger.info(message,extra=context)
        elif level.upper()=="WARNING":
            self.logger.warning(message,extra=context)
        elif level.upper()=="ERROR":
            self.logger.error(message,extra=context)

sys_logger = SystemLogger()

