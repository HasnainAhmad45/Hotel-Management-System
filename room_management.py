
import tkinter as tk
from tkinter import ttk, messagebox
from database import get_db_connection
from utils import center_window, styled_label, styled_entry, styled_button

def show_all_rooms(root):
    """Display all rooms"""
    win = tk.Toplevel(root)
    win.title("All Rooms")
    center_window(win, 900, 400)

    frame = tk.Frame(win)
    frame.pack(fill='both', expand=True, padx=10, pady=10)
    
    columns = ("RoomNo", "RoomType", "Occupancy", "PricePerNight", "Floor", "RoomStatus", "Amenities")
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)
    
    widths = [80, 100, 80, 100, 60, 100, 200]
    for idx, col in enumerate(columns):
        tree.heading(col, text=col)
        tree.column(col, width=widths[idx], anchor="center")
    
    v_scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    h_scroll = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
    
    tree.pack(side="left", fill="both", expand=True)
    v_scroll.pack(side="right", fill="y")
    h_scroll.pack(side="bottom", fill="x")

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT RoomNo, RoomType, Occupancy, PricePerNight, Floor, RoomStatus, Amenities FROM ROOM")
            for row in cursor.fetchall():
                tree.insert("", tk.END, values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load rooms: {e}")
        finally:
            conn.close()

def show_available_rooms(root):
    """Display available rooms only"""
    win = tk.Toplevel(root)
    win.title("Available Rooms")
    center_window(win, 800, 400)

    frame = tk.Frame(win)
    frame.pack(fill='both', expand=True, padx=10, pady=10)
    
    columns = ("RoomNo", "RoomType", "Occupancy", "PricePerNight", "Floor", "Amenities")
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)
    
    widths = [80, 100, 80, 100, 60, 200]
    for idx, col in enumerate(columns):
        tree.heading(col, text=col)
        tree.column(col, width=widths[idx], anchor="center")
    
    v_scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=v_scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    v_scroll.pack(side="right", fill="y")

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT RoomNo, RoomType, Occupancy, PricePerNight, Floor, Amenities 
                FROM ROOM 
                WHERE RoomStatus = 'Available'
            """)
            for row in cursor.fetchall():
                tree.insert("", tk.END, values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load available rooms: {e}")
        finally:
            conn.close()

def add_room_window(root):
    """Add new room"""
    win = tk.Toplevel(root)
    win.title("Add Room")
    win.configure(bg='#f0f0f0')
    center_window(win, 500, 400)
    
    styled_label(win, "Room Number *", 0, 0)
    room_no = styled_entry(win, 0, 1)
    
    styled_label(win, "Room Type *", 1, 0)
    room_type = ttk.Combobox(win, values=["Single", "Double", "Deluxe", "Suite", "Executive", "Presidential"], 
                           font=('Segoe UI', 11), width=27)
    room_type.grid(row=1, column=1, padx=10, pady=5)
    
    styled_label(win, "Occupancy *", 2, 0)
    occupancy = ttk.Combobox(win, values=[1, 2, 3, 4], font=('Segoe UI', 11), width=27)
    occupancy.grid(row=2, column=1, padx=10, pady=5)
    
    styled_label(win, "Price/Night *", 3, 0)
    price = styled_entry(win, 3, 1)
    
    styled_label(win, "Floor", 4, 0)
    floor = ttk.Combobox(win, values=list(range(1, 21)), font=('Segoe UI', 11), width=27)
    floor.grid(row=4, column=1, padx=10, pady=5)
    
    styled_label(win, "Amenities", 5, 0)
    amenities = tk.Text(win, font=('Segoe UI', 11), width=30, height=3)
    amenities.grid(row=5, column=1, padx=10, pady=5)
    
    def add_room():
        if not room_no.get() or not room_type.get() or not price.get():
            messagebox.showerror("Error", "Please fill all required fields")
            return
            
        conn = get_db_connection()
        if not conn:
            return
            
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO ROOM (RoomNo, RoomType, Occupancy, PricePerNight, Floor, Amenities)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (int(room_no.get()), room_type.get(), int(occupancy.get() or 1), 
                  float(price.get()), int(floor.get() or 1), amenities.get("1.0", tk.END).strip()))
            
            conn.commit()
            messagebox.showinfo("Success", "Room added successfully!")
            win.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add room: {e}")
        finally:
            conn.close()
    
    styled_button(win, "Add Room", add_room, 6)
