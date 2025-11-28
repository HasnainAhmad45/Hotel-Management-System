
import tkinter as tk
from tkinter import messagebox
from database import initialize_database
from auth import LoginWindow
from config import APP_TITLE
from utils import center_window
from guest_management import show_all_guests, add_guest_window, remove_guest_window
from room_management import show_all_rooms, show_available_rooms, add_room_window
from booking_management import show_all_bookings, make_booking_window, remove_booking_window
from payment_management import payment_management_window
from dashboard import open_dashboard
from checkin_checkout import checkin_checkout_window

class MainApplication:
    """Main application window"""
    
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.configure(bg='#f0f0f0')
        center_window(self.root, 900, 600)
        
        self.staff_info = None
        self.show_login()
    
    def show_login(self):
        """Show login window"""
        LoginWindow(self.root, self.on_login_success)
    
    def on_login_success(self, staff_info):
        """Handle successful login"""
        self.staff_info = staff_info
        self.show_main_menu()
    
    def show_main_menu(self):
        """Display main menu"""
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.root.geometry('900x600')
        
        # Header
        header = tk.Frame(self.root, bg='#2196F3')
        header.pack(fill='x')
        
        tk.Label(header, text=f"🏨 {APP_TITLE}", font=("Segoe UI", 18, "bold"), 
                bg="#2196F3", fg="white").pack(side='left', padx=20, pady=15)
        
        tk.Label(header, text=f"Welcome, {self.staff_info['full_name']} ({self.staff_info['role']})", 
                font=("Segoe UI", 11), bg="#2196F3", fg="white").pack(side='left', padx=20, pady=15)
        
        logout_btn = tk.Button(header, text="🚪 Logout", command=self.logout,
                              bg="#f44336", fg="white", font=('Segoe UI', 10, 'bold'))
        logout_btn.pack(side='right', padx=20, pady=15)
        
        # Main content
        content = tk.Frame(self.root, bg='#f0f0f0')
        content.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title
        tk.Label(content, text="Main Menu", font=("Segoe UI", 16, "bold"), 
                bg="#f0f0f0").pack(pady=10)
        
        # Buttons grid
        button_frame = tk.Frame(content, bg='#f0f0f0')
        button_frame.pack(fill='both', expand=True, pady=20)
        
        buttons = [
            ("📊 Dashboard", open_dashboard),
            ("👥 Guest Management", self.guest_menu),
            ("🛏️ Room Management", self.room_menu),
            ("📅 Booking Management", self.booking_menu),
            ("✓ Check-In / Check-Out", checkin_checkout_window),
            ("💳 Payment Management", payment_management_window),
        ]
        
        for idx, (label, command) in enumerate(buttons):
            row = idx // 2
            col = idx % 2
            
            btn = tk.Button(button_frame, text=label, command=lambda c=command: c(self.root),
                           bg="#2196F3", fg="white", font=('Segoe UI', 12, 'bold'),
                           height=4, relief='raised', bd=2)
            btn.grid(row=row, column=col, padx=15, pady=15, sticky='nsew')
        
        button_frame.grid_rowconfigure(0, weight=1)
        button_frame.grid_rowconfigure(1, weight=1)
        button_frame.grid_rowconfigure(2, weight=1)
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
    
    def guest_menu(self, root):
        """Guest management submenu"""
        menu_win = tk.Toplevel(root)
        menu_win.title("Guest Management")
        menu_win.configure(bg='#f0f0f0')
        center_window(menu_win, 400, 300)
        
        tk.Label(menu_win, text="Guest Management", font=('Segoe UI', 14, 'bold'), 
                bg='#f0f0f0').pack(pady=20)
        
        tk.Button(menu_win, text="View All Guests", command=lambda: show_all_guests(root),
                 bg="#2196F3", fg="white", font=('Segoe UI', 11, 'bold'),
                 width=30).pack(pady=10)
        
        tk.Button(menu_win, text="Add New Guest", command=lambda: add_guest_window(root),
                 bg="#4CAF50", fg="white", font=('Segoe UI', 11, 'bold'),
                 width=30).pack(pady=10)

        tk.Button(menu_win, text="Remove Guest", command=lambda: remove_guest_window(root),
         bg="#f44336", fg="white", font=('Segoe UI', 11, 'bold'),
         width=30).pack(pady=10)
    
    def room_menu(self, root):
        """Room management submenu"""
        menu_win = tk.Toplevel(root)
        menu_win.title("Room Management")
        menu_win.configure(bg='#f0f0f0')
        center_window(menu_win, 400, 300)
        
        tk.Label(menu_win, text="Room Management", font=('Segoe UI', 14, 'bold'), 
                bg='#f0f0f0').pack(pady=20)
        
        tk.Button(menu_win, text="View All Rooms", command=lambda: show_all_rooms(root),
                 bg="#2196F3", fg="white", font=('Segoe UI', 11, 'bold'),
                 width=30).pack(pady=10)
        
        tk.Button(menu_win, text="View Available Rooms", command=lambda: show_available_rooms(root),
                 bg="#2196F3", fg="white", font=('Segoe UI', 11, 'bold'),
                 width=30).pack(pady=10)
        
        tk.Button(menu_win, text="Add New Room", command=lambda: add_room_window(root),
                 bg="#4CAF50", fg="white", font=('Segoe UI', 11, 'bold'),
                 width=30).pack(pady=10)
    
    def booking_menu(self, root):
        """Booking management submenu"""
        menu_win = tk.Toplevel(root)
        menu_win.title("Booking Management")
        menu_win.configure(bg='#f0f0f0')
        center_window(menu_win, 400, 300)
        
        tk.Label(menu_win, text="Booking Management", font=('Segoe UI', 14, 'bold'), 
                bg='#f0f0f0').pack(pady=20)
        
        tk.Button(menu_win, text="View All Bookings", command=lambda: show_all_bookings(root),
                 bg="#2196F3", fg="white", font=('Segoe UI', 11, 'bold'),
                 width=30).pack(pady=10)
        
        tk.Button(menu_win, text="Make New Booking", command=lambda: make_booking_window(root),
                 bg="#4CAF50", fg="white", font=('Segoe UI', 11, 'bold'),
                 width=30).pack(pady=10)
        
        tk.Button(menu_win, text="Remove Booking", command=lambda: remove_booking_window(root),
                 bg="#f44336", fg="white", font=('Segoe UI', 11, 'bold'),
                 width=30).pack(pady=10)
    
    def logout(self):
        """Logout user"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.staff_info = None
            self.show_login()

def main():
    """Main entry point"""
    root = tk.Tk()
    root.configure(bg='#f0f0f0')
    
    # Initialize database
    initialize_database()
    
    # Start application
    app = MainApplication(root)
    root.mainloop()

if __name__ == "__main__":
    main()

