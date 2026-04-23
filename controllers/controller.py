from models.models import *
from services.excel_services import ExcelService
from utils.logger_manager import sys_logger

class BaseController:
    def __init__(self,view):
        self.view = view

class FileController(BaseController):
    def __init__(self, view, excel_service: ExcelService):
        super().__init__(view)
        self.excel_service = excel_service
    def load_device_from_file(self,file_path):
        success_count=0
        error_count=0
        error_logs=[]
        device_list=[]
        try:
            device_list_raw = ExcelService.read_device_excel_file(file_path)
            for device_dict in device_list_raw:
                new_device=DeviceModel(
                    hostname=str(device_dict['Host Name']).strip(),
                    host=str(device_dict['Host']).strip(),
                    device_type=str(device_dict['Device Type']).strip(),
                )
                check_result = self.check_new_device_in_device_list(new_device,device_list)
                if check_result:
                    error_count+=1
                    error_logs.append(new_device.hostname +" duplicate")
                else:
                    success_count+=1
                    device_list.append(new_device)

            message=f"Success to add: {success_count} device(s)"
            if len(error_logs)>0:
                details="\n".join(error_logs)
                message+=f"\n\n Attention Error: \n{details}"
            self.view.write_log(message)
            sys_logger.log("INFO",message)

            return device_list
        except Exception as e:
            sys_logger.log("ERROR",f"Excel File Controller error: {str(e)}")
            self.view.write_log(f"Excel File Controller error: {str(e)}")
            return[]

    @staticmethod
    def check_new_device_in_device_list(new_device,device_list):
        return any(d.hostname == new_device.hostname or d.host == new_device.host for d in device_list)








