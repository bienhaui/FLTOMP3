import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import subprocess
import os
import threading
import json

# Các đường dẫn mặc định của FL Studio để tìm kiếm tự động
FL_STUDIO_SEARCH_PATHS = [
    r"C:\Program Files\Image-Line\FL Studio 20\FL64.exe",
    r"C:\Program Files\Image-Line\FL Studio 21\FL64.exe",
    r"C:\Program Files\Image-Line\FL Studio 2025\FL64.exe",
    
]

class FLPToMP3Converter:
    def __init__(self, root):
        self.root = root
        self.root.title("FLP to MP3 Converter - Antigravity")
        self.root.geometry("600x500")
        self.root.configure(bg="#1e1e1e")

        self.config_file = "config.json"
        self.fl_path = self.find_fl_studio()
        self.selected_flp_files = []
        self.selected_mp3_files = []
        self.sample_flp_path = self.load_config()

        self.setup_ui()

    def load_config(self):
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    return config.get("sample_flp_path", "")
        except:
            pass
        return ""

    def save_config(self):
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump({"sample_flp_path": self.sample_flp_path}, f)
        except:
            pass

    def find_fl_studio(self):
        for path in FL_STUDIO_SEARCH_PATHS:
            if os.path.exists(path):
                return path
        return ""

    def setup_ui(self):
        # Tiêu đề
        title_label = tk.Label(
            self.root, text="Chuyển đổi FLP sang MP3", 
            font=("Segoe UI", 16, "bold"), fg="#ffffff", bg="#1e1e1e", pady=20
        )
        title_label.pack()

        # Nút chọn file
        btn_frame = tk.Frame(self.root, bg="#1e1e1e")
        btn_frame.pack(pady=10)

        self.select_flp_btn = tk.Button(
            btn_frame, text="Chọn các file .flp", 
            command=self.select_flp_files,
            font=("Segoe UI", 10), bg="#4a4a4a", fg="white", 
            width=20, height=2, bd=0, activebackground="#606060"
        )
        self.select_flp_btn.pack(side=tk.LEFT, padx=10)

        self.select_mp3_btn = tk.Button(
            btn_frame, text="Chọn các file .mp3", 
            command=self.select_mp3_files,
            font=("Segoe UI", 10), bg="#4a4a4a", fg="white", 
            width=20, height=2, bd=0, activebackground="#606060"
        )
        self.select_mp3_btn.pack(side=tk.LEFT, padx=10)

        self.run_flp_btn = tk.Button(
            btn_frame, text="Bắt đầu xuất MP3", 
            command=self.start_flp_conversion,
            font=("Segoe UI", 10, "bold"), bg="#28a745", fg="white", 
            width=20, height=2, bd=0, activebackground="#218838",
            state=tk.DISABLED
        )
        self.run_flp_btn.pack(side=tk.LEFT, padx=10)

        # Frame cho nút project mẫu
        sample_frame = tk.Frame(self.root, bg="#1e1e1e")
        sample_frame.pack(pady=10)

        self.select_sample_btn = tk.Button(
            sample_frame, text="Chọn Project mẫu (.flp)", 
            command=self.select_sample_flp,
            font=("Segoe UI", 10), bg="#4a4a4a", fg="white", 
            width=25, height=2, bd=0, activebackground="#606060"
        )
        self.select_sample_btn.pack(side=tk.LEFT, padx=10)

        self.run_sample_btn = tk.Button(
            sample_frame, text="Chạy qua Project mẫu", 
            command=self.start_sample_conversion,
            font=("Segoe UI", 10, "bold"), bg="#007bff", fg="white", 
            width=25, height=2, bd=0, activebackground="#0056b3",
            state=tk.DISABLED
        )
        self.run_sample_btn.pack(side=tk.LEFT, padx=10)

        # Hiển thị đường dẫn project mẫu
        path_frame = tk.Frame(self.root, bg="#1e1e1e")
        path_frame.pack(pady=2, fill=tk.X, padx=20)
        
        tk.Label(path_frame, text="Project mẫu:", font=("Segoe UI", 9), fg="#aaaaaa", bg="#1e1e1e").pack(side=tk.LEFT)
        
        self.sample_entry = tk.Entry(path_frame, font=("Segoe UI", 9), bg="#2d2d2d", fg="#ffffff", bd=1, insertbackground="white")
        self.sample_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        if self.sample_flp_path:
            self.sample_entry.insert(0, self.sample_flp_path)
            
        self.sample_entry.bind("<KeyRelease>", self.on_sample_entry_change)

        # Hiển thị đường dẫn FL Studio
        self.path_label = tk.Label(
            self.root, text=f"FL Studio: {self.fl_path if self.fl_path else 'Không tìm thấy!'}",
            font=("Segoe UI", 9), fg="#aaaaaa", bg="#1e1e1e"
        )
        self.path_label.pack(pady=5)

        # Khu vực nhật ký (Logs)
        self.log_area = scrolledtext.ScrolledText(
            self.root, width=70, height=12, 
            bg="#2d2d2d", fg="#d4d4d4", font=("Consolas", 10),
            padx=10, pady=10, bd=0
        )
        self.log_area.pack(pady=10, padx=20)
        self.log("Sẵn sàng. Vui lòng chọn file .flp để tiếp tục.")

    def log(self, message):
        self.root.after(0, lambda: self._log_internal(message))

    def _log_internal(self, message):
        self.log_area.insert(tk.END, f"> {message}\n")
        self.log_area.see(tk.END)

    def on_sample_entry_change(self, event):
        self.sample_flp_path = self.sample_entry.get()
        self.save_config()
        self.check_run_buttons()



    def select_flp_files(self):
        files = filedialog.askopenfilenames(
            title="Chọn file dự án FL Studio",
            filetypes=[("FL Studio Project", "*.flp")]
        )
        if files:
            self.selected_flp_files = list(files)
            self.log(f"Đã chọn {len(self.selected_flp_files)} file .flp.")
            self.check_run_buttons()
        else:
            self.log("Chưa chọn file .flp nào.")

    def select_mp3_files(self):
        files = filedialog.askopenfilenames(
            title="Chọn file MP3",
            filetypes=[("MP3 Files", "*.mp3")]
        )
        if files:
            self.selected_mp3_files = list(files)
            self.log(f"Đã chọn {len(self.selected_mp3_files)} file .mp3.")
            self.check_run_buttons()
        else:
            self.log("Chưa chọn file .mp3 nào.")

    def select_sample_flp(self):
        file = filedialog.askopenfilename(
            title="Chọn Project mẫu FL Studio",
            filetypes=[("FL Studio Project", "*.flp")]
        )
        if file:
            self.sample_flp_path = file
            self.sample_entry.delete(0, tk.END)
            self.sample_entry.insert(0, file)
            self.save_config()
            self.log(f"Đã chọn project mẫu: {os.path.basename(file)}")
            self.check_run_buttons()
        else:
            self.log("Chưa chọn project mẫu.")

    def check_run_buttons(self):
        if self.selected_flp_files:
            self.run_flp_btn.config(state=tk.NORMAL)
        else:
            self.run_flp_btn.config(state=tk.DISABLED)
        
        if self.selected_mp3_files and self.sample_flp_path:
            self.run_sample_btn.config(state=tk.NORMAL)
        else:
            self.run_sample_btn.config(state=tk.DISABLED)

    def start_flp_conversion(self):
        if not self.fl_path:
            messagebox.showerror("Lỗi", "Không tìm thấy FL64.exe. Vui lòng kiểm tra lại cài đặt FL Studio.")
            return

        self.run_flp_btn.config(state=tk.DISABLED)
        self.select_flp_btn.config(state=tk.DISABLED)
        self.select_mp3_btn.config(state=tk.DISABLED)
        
        # Chạy trong thread riêng để không làm treo giao diện
        thread = threading.Thread(target=self.run_flp_batch_convert)
        thread.start()

    def run_flp_batch_convert(self):
        total = len(self.selected_flp_files)
        for i, flp_path in enumerate(self.selected_flp_files, 1):
            filename = os.path.basename(flp_path)
            self.log(f"[{i}/{total}] Đang xử lý: {filename}...")
            
            # Chuẩn hóa đường dẫn
            flp_path = os.path.abspath(flp_path)
            
            # Lệnh chính xác như user đã test thành công: FL64.exe /Emp3 /R "Path"
            # Cần bao quanh đường dẫn bằng ngoặc kép
            command_str = f'"{self.fl_path}" /Emp3 /R "{flp_path}"'
            
            try:
                # Chạy quá trình ẩn (không hiện cửa sổ terminal)
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                
                process = subprocess.Popen(
                    command_str, 
                    stdout=subprocess.PIPE, 
                    stderr=subprocess.PIPE,
                    startupinfo=startupinfo,
                    cwd=os.path.dirname(self.fl_path),
                    shell=True
                )
                
                # Đọc output để log nếu cần thiết (không bắt buộc nhưng tốt cho debug)
                stdout, stderr = process.communicate()
                
                if process.returncode == 0:
                    self.log(f"Hoàn thành: {filename}")
                else:
                    self.log(f"Lỗi (Exit Code {process.returncode}) với file: {filename}")
                    if stderr:
                        try:
                            self.log(f"Chi tiết: {stderr.decode('utf-8', errors='ignore')[:200]}")
                        except: pass

            except Exception as e:
                self.log(f"Lỗi khi xử lý {filename}: {str(e)}")

        self.log("=== TẤT CẢ ĐÃ HOÀN THÀNH ===")
        messagebox.showinfo("Thành công", "Đã hoàn thành quá trình xuất file MP3!")
        
        self.run_flp_btn.config(state=tk.NORMAL)
        self.select_flp_btn.config(state=tk.NORMAL)
        self.select_mp3_btn.config(state=tk.NORMAL)

    def start_sample_conversion(self):
        if not self.fl_path:
            messagebox.showerror("Lỗi", "Không tìm thấy FL64.exe. Vui lòng kiểm tra lại cài đặt FL Studio.")
            return

        self.run_sample_btn.config(state=tk.DISABLED)
        self.select_mp3_btn.config(state=tk.DISABLED)
        self.select_sample_btn.config(state=tk.DISABLED)
        
        # Chạy trong thread riêng để không làm treo giao diện
        thread = threading.Thread(target=self.run_sample_batch_convert)
        thread.start()

    def run_sample_batch_convert(self):
        total = len(self.selected_mp3_files)
        sample_dir = os.path.dirname(self.sample_flp_path)
        input_mau_path = os.path.join(sample_dir, "input_mau.mp3")
        
        for i, mp3_path in enumerate(self.selected_mp3_files, 1):
            filename = os.path.basename(mp3_path)
            self.log(f"[{i}/{total}] Đang xử lý: {filename}...")
            
            try:
                # Copy file MP3 đè lên input_mau.mp3
                self.log(f"  - Copy file MP3 lên project mẫu...")
                import shutil
                shutil.copy2(mp3_path, input_mau_path)
                self.log(f"  - Copy thành công")
                
                # Chuẩn hóa đường dẫn
                sample_flp_abs = os.path.abspath(self.sample_flp_path)
                
                # Lấy tên file MP3 không có extension
                mp3_name_without_ext = os.path.splitext(filename)[0]
                output_mp3_name = f"{mp3_name_without_ext}_master.mp3"
                output_mp3_path = os.path.join(os.path.dirname(mp3_path), output_mp3_name)
                
                # Lệnh render với FL64
                command_str = f'"{self.fl_path}" /Emp3 /R "{sample_flp_abs}"'
                
                self.log(f"  - Mở FL Studio và render...")
                
                # Chạy quá trình ẩn (không hiện cửa sổ terminal)
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                
                process = subprocess.Popen(
                    command_str, 
                    stdout=subprocess.PIPE, 
                    stderr=subprocess.PIPE,
                    startupinfo=startupinfo,
                    cwd=os.path.dirname(self.fl_path),
                    shell=True
                )
                
                stdout, stderr = process.communicate()
                
                if process.returncode == 0:
                    self.log(f"  - Render thành công")
                    # Tìm file MP3 được render và rename
                    # FL Studio thường render vào thư mục của project
                    sample_name_without_ext = os.path.splitext(os.path.basename(self.sample_flp_path))[0]
                    rendered_mp3 = os.path.join(sample_dir, f"{sample_name_without_ext}.mp3")
                    
                    if os.path.exists(rendered_mp3):
                        shutil.move(rendered_mp3, output_mp3_path)
                        self.log(f"Hoàn thành: {output_mp3_name}")
                    else:
                        self.log(f"  - Cảnh báo: Không tìm thấy file MP3 được render")
                else:
                    self.log(f"Lỗi (Exit Code {process.returncode}) với file: {filename}")
                    if stderr:
                        try:
                            self.log(f"Chi tiết: {stderr.decode('utf-8', errors='ignore')[:200]}")
                        except: pass

            except Exception as e:
                self.log(f"Lỗi khi xử lý {filename}: {str(e)}")

        self.log("=== TẤT CẢ ĐÃ HOÀN THÀNH ===")
        messagebox.showinfo("Thành công", "Đã hoàn thành quá trình xử lý với project mẫu!")
        
        self.run_sample_btn.config(state=tk.NORMAL)
        self.select_mp3_btn.config(state=tk.NORMAL)
        self.select_sample_btn.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = FLPToMP3Converter(root)
    root.mainloop()
