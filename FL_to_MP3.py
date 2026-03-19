import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import subprocess
import os
import threading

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
        self.root.geometry("600x450")
        self.root.configure(bg="#1e1e1e")

        self.fl_path = self.find_fl_studio()
        self.selected_files = []

        self.setup_ui()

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

        self.select_btn = tk.Button(
            btn_frame, text="Chọn các file .flp", 
            command=self.select_files,
            font=("Segoe UI", 10), bg="#4a4a4a", fg="white", 
            width=20, height=2, bd=0, activebackground="#606060"
        )
        self.select_btn.pack(side=tk.LEFT, padx=10)

        self.run_btn = tk.Button(
            btn_frame, text="Bắt đầu xuất MP3", 
            command=self.start_conversion,
            font=("Segoe UI", 10, "bold"), bg="#28a745", fg="white", 
            width=20, height=2, bd=0, activebackground="#218838",
            state=tk.DISABLED
        )
        self.run_btn.pack(side=tk.LEFT, padx=10)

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

    def select_files(self):
        files = filedialog.askopenfilenames(
            title="Chọn file dự án FL Studio",
            filetypes=[("FL Studio Project", "*.flp")]
        )
        if files:
            self.selected_files = list(files)
            self.log(f"Đã chọn {len(self.selected_files)} file.")
            self.run_btn.config(state=tk.NORMAL)
        else:
            self.log("Chưa chọn file nào.")

    def start_conversion(self):
        if not self.fl_path:
            messagebox.showerror("Lỗi", "Không tìm thấy FL64.exe. Vui lòng kiểm tra lại cài đặt FL Studio.")
            return

        self.run_btn.config(state=tk.DISABLED)
        self.select_btn.config(state=tk.DISABLED)
        
        # Chạy trong thread riêng để không làm treo giao diện
        thread = threading.Thread(target=self.run_batch_convert)
        thread.start()

    def run_batch_convert(self):
        total = len(self.selected_files)
        for i, flp_path in enumerate(self.selected_files, 1):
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
                    cwd=os.path.dirname(self.fl_path), # Quan trọng: Chạy từ thư mục FL như user mô tả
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
        
        self.run_btn.config(state=tk.NORMAL)
        self.select_btn.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = FLPToMP3Converter(root)
    root.mainloop()
