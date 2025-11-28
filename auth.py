
import tkinter as tk
from tkinter import messagebox
from database import get_db_connection
from utils import center_window, hash_password
from config import APP_TITLE

class LoginWindow:
    """Login window for user authentication"""
    
    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success
        self.setup_login_window()
    
    def setup_login_window(self):
        """Create login window UI"""
        self.win = tk.Toplevel(self.root)
        self.win.title(f"{APP_TITLE} - Login")
        self.win.configure(bg='#f0f0f0')
        self.win.resizable(False, False)
        center_window(self.win, 400, 300)
        self.win.grab_set()
        
        # Title
        tk.Label(self.win, text=f"🏨 {APP_TITLE}", 
                font=("Segoe UI", 16, "bold"), bg="#f0f0f0").pack(pady=20)
        
        # Login Frame
        login_frame = tk.Frame(self.win, bg="#f0f0f0")
        login_frame.pack(pady=20, padx=40, fill='both')
        
        tk.Label(login_frame, text="Username:", font=('Segoe UI', 11), 
                bg="#f0f0f0").grid(row=0, column=0, sticky='w', pady=5)
        self.username_entry = tk.Entry(login_frame, font=('Segoe UI', 11), width=25)
        self.username_entry.grid(row=0, column=1, pady=5, padx=10)
        
        tk.Label(login_frame, text="Password:", font=('Segoe UI', 11), 
                bg="#f0f0f0").grid(row=1, column=0, sticky='w', pady=5)
        self.password_entry = tk.Entry(login_frame, font=('Segoe UI', 11), 
                                     width=25, show='*')
        self.password_entry.grid(row=1, column=1, pady=5, padx=10)
        
        # Bind Enter key
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # Login Button
        tk.Button(login_frame, text="Login", command=self.login, 
                 bg="#2196F3", fg="white", font=('Segoe UI', 11, 'bold'),
                 width=15).grid(row=2, column=0, columnspan=2, pady=20)
        
        # Default credentials hint
        tk.Label(login_frame, text="Default: admin / admin123", 
                font=('Segoe UI', 9), bg="#f0f0f0", fg="gray").grid(row=3, column=0, columnspan=2)
        
        self.username_entry.focus()
    
    def login(self):
        """Authenticate user"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return
        
        conn = get_db_connection()
        if not conn:
            return
        
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT StaffID, PasswordHash, Role, FullName FROM STAFF WHERE Username = %s AND IsActive = TRUE",
                (username,)
            )
            result = cursor.fetchone()
            
            if result and result[1] == hash_password(password):
                staff_info = {
                    'staff_id': result[0],
                    'role': result[2],
                    'full_name': result[3]
                }
                self.win.destroy()
                self.on_login_success(staff_info)
            else:
                messagebox.showerror("Error", "Invalid username or password")
        
        except Exception as err:
            messagebox.showerror("Database Error", str(err))
        finally:
            conn.close()
