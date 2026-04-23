import os
import tkinter as tk
from tkinter import messagebox, filedialog
from tkinter.ttk import Treeview
from controllers.controller import FileController
from controllers.ssh_controller import SSHController
from services.excel_services import ExcelService
from utils.logger_manager import sys_logger
from datetime import datetime

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Network Device Backup Tool")
        self.geometry("950x750")
        self.configure(background="white")
        self.device_list = []
        self.entry_username=None
        self.entry_password=None
        self.entry_enable_password=None
        self.spin_threads=None
        self.thread=None
        self.table_frame=None
        self.tree=None
        self.log_text=None
        self.init_ui()
        self.Excel_service = ExcelService()
        self.File_ctrl = FileController(self,self.Excel_service)
        self.ssh_ctrl=SSHController(self)


    def init_ui(self):
        main_container = tk.Frame(self)
        main_container.pack(fill="both",padx=10,pady=10)

        upper_row=tk.Frame(main_container)
        upper_row.pack(fill="x",side="top",expand=True)

        input_frame = tk.LabelFrame(upper_row,text="Login Account")
        input_frame.pack(side="left",fill="x",padx=10,pady=10)
        tk.Label(input_frame,text="Username").grid(row=0,column=0)
        self.entry_username = tk.Entry(input_frame,textvariable=tk.StringVar())
        self.entry_username.grid(row=0,column=1)
        tk.Label(input_frame,text="Password").grid(row=1,column=0)
        self.entry_password = tk.Entry(input_frame,textvariable=tk.StringVar(),show="*")
        self.entry_password.grid(row=1,column=1)
        self.entry_password.grid(row=1,column=1)
        tk.Label(input_frame,text="Enable password").grid(row=2,column=0)
        self.entry_enable_password = tk.Entry(input_frame,textvariable=tk.StringVar(),show="*")
        self.entry_enable_password.grid(row=2,column=1)

        load_frame = tk.LabelFrame(upper_row,text="Load Device")
        load_frame.pack(side="left",fill="x",padx=10,pady=10)
        btn_load_data=tk.Button(
            load_frame,
            text="Load Device",
            width=10,height=1,bg="white",fg="black",
            font=("Arial", 12),
            command=self.load_device_from_excel
        )
        btn_load_data.grid(row=0,column=0,padx=10,pady=10)

        btn_start_stop_frame = tk.LabelFrame(upper_row)
        btn_start_stop_frame.pack(side="right",fill="x",padx=10,pady=10)
        btn_start=tk.Button(
            btn_start_stop_frame,
            text="Start",
            width=5,height=1,bg="Green",fg="Black",
            font=("Arial", 12),
            command=self.start
        )
        btn_start.grid(row=0,column=0,padx=10,pady=10)
        btn_stop=tk.Button(
            btn_start_stop_frame,
            text="Stop",
            width=5,height=1,bg="Red",fg="Black",
            font=("Arial", 12),
            command=self.stop
        )
        btn_stop.grid(row=1,column=0,padx=10,pady=10)

        thread_frame = tk.Frame(upper_row)
        thread_frame.pack(side="right", fill="x", padx=10, pady=10)
        tk.Label(thread_frame, text="Max Thread", font=("Arial",12)).pack(side="left", padx=10, pady=10)
        self.spin_threads = tk.Spinbox(thread_frame,font=("Arial",12,"bold"), from_=1, to=50, width=5)
        self.spin_threads.delete(0, "end")
        self.spin_threads.insert(0, "2")
        self.spin_threads.pack(side="right", padx=10, pady=10)

        self.table_frame = tk.Frame(self)
        self.table_frame.pack(padx=10,pady=10,fill="both",expand=True)
        self.tree=Treeview(self.table_frame,show="headings")
        default_table_cols=[
            ("No.","No.",40),
            ("hostname","Host Name",150),
            ("host","IP Address",150),
            ("device_type","Device Type",150),
            ("status","Status",200),
        ]
        self.update_format_table_data(default_table_cols)

        tree_scrollbar = tk.Scrollbar(self.table_frame,orient="vertical",command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.tag_configure("success",foreground="green")
        self.tree.tag_configure("fail",foreground="red")
        tree_scrollbar.pack(side="right",fill="y")

        self.log_text = tk.Text(self,height=10,width=90,state="disabled",bg="#222",fg="#0f0")
        self.log_text.pack(pady=20,padx=20)
        self.write_log("Your system is ready")


    def update_format_table_data(self,columns_config,table_type="general"):
        self._clear_table()
        new_cols = [col[0] for col in columns_config]
        self.tree["columns"] = new_cols

        for col_id, col_name, col_width in columns_config:
            self.tree.heading(col_id,text=col_name)
            if col_id=="status":
                self.tree.column(col_id, width=col_width, anchor="center",stretch=True)
            else:
                self.tree.column(col_id, width=col_width, anchor="center",stretch=False)

    def _clear_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def load_device_from_excel(self):
        file_path = filedialog.askopenfilename(filetypes=(("Excel files", "*.xlsx *.xls"), ("All files", "*.*")))
        if file_path:
            try:
                device_list=self.File_ctrl.load_device_from_file(file_path)
                if device_list:
                    self.device_list=device_list
                    self.display_device_list_to_table(device_list)
                    messagebox.showinfo("Success", "Device successfully loaded")
            except Exception as e:
                sys_logger.log("ERROR",f"Failed to load device {str(e)}")
                self.show_error(f"Failed to load device {str(e)}")

    def show_error(self,message):
        messagebox.showerror("Error", message)

    def display_device_list_to_table(self,device_list):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for device in device_list:
            hostname = device.hostname
            host = device.host
            device_type = device.device_type
            status = "none"
            iid=self.tree.insert("","end",values=(device_list.index(device),hostname,host,device_type,status))
            device.ui_id=iid
    def update_table_status(self,device,text):
        try:
            device.status = text
            status_tag=""
            lower_text= text.lower()
            if "backup successful" in lower_text:
                status_tag="success"
            elif "failed" in lower_text or "fail" in lower_text or "error" in lower_text:
                status_tag="fail"
            if hasattr(device,"ui_id"):
                self.after(0,lambda d=device.ui_id,t=text, s=status_tag: (
                    self.tree.set(d,"status",t),
                    self.tree.item(d,tags=(s,)),
                    self.tree.see(d)
                ))
        except Exception as e:
            sys_logger.log("ERROR",f"Failed to update status of device {str(e)}")

    def start(self):
        try:
            if not self.device_list:
                self.show_error("No devices to backup")
                return
            device_list = self.normalize_devices_list(self.device_list)
            print(device_list)
            if not device_list:
                return
            max_threads = int(self.spin_threads.get())
            self.ssh_ctrl.run_workflow(device_list, max_threads)
        except Exception as e:
            sys_logger.log("ERROR", f"Failed to start device {str(e)}")

    def handel_input_infor(self):
        username=self.entry_username.get()
        if not username:
            messagebox.showerror("Error", "Please enter username")
            return []
        password=self.entry_password.get()
        if not password:
            messagebox.showerror("Error", "Please enter password")
            return[]
        secret= self.entry_enable_password.get()
        login_info={
            "username":username,
            "password":password,
            "secret":secret
        }
        return login_info

    def normalize_devices_list(self,device_list):
        sys_logger.log("INFO",f"Start Normalizing devices list")
        login_info = self.handel_input_infor()
        if not login_info:
            return []
        os.makedirs("logs/sessions",exist_ok=True)
        try:
            for device in device_list:
                dev_backup_dir = os.path.join("backup", f"{device.hostname}_{device.host}")
                dev_log_session_dir = os.path.join("logs", "sessions", f"{device.hostname}_{device.host}")
                os.makedirs(dev_backup_dir, exist_ok=True)
                device.username = login_info["username"]
                device.password = login_info["password"]
                device.secret = login_info["secret"]
                device.session_log = os.path.join(dev_log_session_dir, f"{device.hostname}_{device.host}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log")
                device.backup_path = os.path.join(dev_backup_dir, f"{device.hostname}_{device.host}_{datetime.now().strftime("%Y%m%d_%H%M%S")}_config")
            sys_logger.log("INFO",f"Normalizing devices list successfully")
            return device_list
        except Exception as e:
            sys_logger.log("ERROR",f"Failed to create logs directory {str(e)}")
            return []

    def stop(self):
        if messagebox.askokcancel("Confirm", "Do you want to stop all process?"):
            self.ssh_ctrl.stop_workflow()
            messagebox.showinfo("Stopped", "Stop signal has been sent to all processes")

    def write_log(self,message):
        self.log_text.config(state="normal")
        if isinstance(message, tuple):
            message = " - ".join(str(item) for item in message)
        tag = "info"
        if "Error" in str(message):
            tag = "error"
        self.log_text.insert(tk.END, f">{message}\n", tag)
        self.log_text.tag_config("info", foreground="green")
        self.log_text.tag_config("error", foreground="red")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

