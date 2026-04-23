import pandas as pd
import os
class ExcelService:
    @staticmethod
    def validate_file(file_path):
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Cannot find the file at : {file_path}")
        if not file_path.endswith(('.xlsx','.xls')):
            raise ValueError("Format file is Excel. Please chose Excel file")

    @staticmethod
    def read_device_excel_file(file_path):
        ExcelService.validate_file(file_path)
        try:
            df = pd.read_excel(file_path)
            df.columns = df.columns.str.strip()
            df = df.dropna(how='all')
            if not "Host Name" in df.columns:
                raise KeyError ("No Hostname column in excel file")
            if not "Host" in df.columns:
                raise KeyError ("No Host column in excel file")
            return df.to_dict(orient='records')
        except Exception as e:
            raise Exception(f"Error while reading file {e}")
