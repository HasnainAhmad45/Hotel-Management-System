

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from database import get_db_connection
from utils import center_window

def open_dashboard(root):
    """Open dashboard with statistics"""
    win = tk.Toplevel(root)
    win.title("Dashboard")
    win.configure(bg='#f0f0f0')
    center_window(win, 1000, 700)
    
    # Key Metrics Frame
    metrics_frame = tk.Frame(win, bg='#f0f0f0')
    metrics_frame.pack(fill='x', padx=10, pady=10)
    
    def create_metric_card(parent, title, value, color):
        card = tk.Frame(parent, bg=color, relief='raised', bd=2)
        card.pack(side='left', fill='x', expand=True, padx=5, pady=5)
        
        tk.Label(card, text=title, font=('Segoe UI', 10), bg=color, fg='white').pack(pady=5)
        tk.Label(card, text=str(value), font=('Segoe UI', 16, 'bold'), bg=color, fg='white').pack(pady=5)
        return card
    
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM GUEST")
            total_guests = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM ROOM")
            total_rooms = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM ROOM WHERE RoomStatus = 'Occupied'")
            occupied_rooms = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM BOOKING WHERE ArrivalDate = %s AND Status = 'Confirmed'", (date.today(),))
            today_checkins = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM BOOKING WHERE DepartureDate = %s AND Status = 'Checked-In'", (date.today(),))
            today_checkouts = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COALESCE(SUM(TotalAmount), 0) FROM BOOKING 
                WHERE MONTH(BookingDate) = MONTH(CURDATE()) 
                AND YEAR(BookingDate) = YEAR(CURDATE())
                AND PaymentStatus = 'Paid'
            """)
            monthly_revenue = cursor.fetchone()[0]
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load metrics: {e}")
            return
        finally:
            conn.close()
    
    create_metric_card(metrics_frame, "Total Guests", total_guests, "#2196F3")
    create_metric_card(metrics_frame, "Total Rooms", total_rooms, "#4CAF50")
    create_metric_card(metrics_frame, "Occupied Rooms", occupied_rooms, "#FF9800")
    create_metric_card(metrics_frame, "Today's Check-ins", today_checkins, "#9C27B0")
    create_metric_card(metrics_frame, "Today's Check-outs", today_checkouts, "#F44336")
    create_metric_card(metrics_frame, "Monthly Revenue", f"${monthly_revenue:.2f}", "#607D8B")
    
    # Recent Bookings
    recent_frame = tk.Frame(win, bg='#f0f0f0')
    recent_frame.pack(fill='both', expand=True, padx=10, pady=10)
    
    tk.Label(recent_frame, text="Recent Bookings", font=('Segoe UI', 12, 'bold'), 
            bg="#f0f0f0").pack(anchor='w')
    
    tree_frame = tk.Frame(recent_frame)
    tree_frame.pack(fill='both', expand=True)
    
    columns = ("BookingID", "Guest", "Room", "Arrival", "Departure", "Status", "Payment")
    tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
    
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120, anchor="center")
    
    v_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=v_scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    v_scroll.pack(side="right", fill="y")
    
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT b.BookingID, CONCAT(g.FirstName, ' ', g.LastName), b.RoomNo, 
                       b.ArrivalDate, b.DepartureDate, b.Status, b.PaymentStatus
                FROM BOOKING b
                JOIN GUEST g ON b.GuestID = g.GuestID
                ORDER BY b.BookingDate DESC
                LIMIT 20
            """)
            
            for row in cursor.fetchall():
                tree.insert("", tk.END, values=row)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load recent bookings: {e}")
        finally:
            conn.close()
