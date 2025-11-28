# ============================================================================
# FILE 10: checkin_checkout.py (FIXED)
# Check-in and check-out operations
# ============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from database import get_db_connection
from utils import center_window

def checkin_checkout_window(root):
    """Check-in/Check-out management window"""
    win = tk.Toplevel(root)
    win.title("Check-In / Check-Out")
    win.configure(bg='#f0f0f0')
    center_window(win, 1000, 600)
    
    notebook = ttk.Notebook(win)
    notebook.pack(fill='both', expand=True, padx=10, pady=10)
    
    # ==================== CHECK-IN TAB ====================
    checkin_frame = tk.Frame(notebook, bg='#f0f0f0')
    notebook.add(checkin_frame, text="Check-In")
    
    tk.Label(checkin_frame, text="Check-In Bookings (Status: Confirmed)", font=('Segoe UI', 12, 'bold'), 
            bg='#f0f0f0').pack(anchor='w', padx=10, pady=5)
    
    frame1 = tk.Frame(checkin_frame, bg='#f0f0f0')
    frame1.pack(fill='both', expand=True, padx=10, pady=10)
    
    columns = ("BookingID", "Guest", "Room", "Arrival", "Departure", "Status")
    checkin_tree = ttk.Treeview(frame1, columns=columns, show="headings", height=15)
    
    for col in columns:
        checkin_tree.heading(col, text=col)
        checkin_tree.column(col, width=100, anchor="center")
    
    v_scroll1 = ttk.Scrollbar(frame1, orient="vertical", command=checkin_tree.yview)
    h_scroll1 = ttk.Scrollbar(frame1, orient="horizontal", command=checkin_tree.xview)
    checkin_tree.configure(yscrollcommand=v_scroll1.set, xscrollcommand=h_scroll1.set)
    checkin_tree.pack(side="left", fill="both", expand=True)
    v_scroll1.pack(side="right", fill="y")
    h_scroll1.pack(side="bottom", fill="x")
    
    def load_checkin_bookings():
        for item in checkin_tree.get_children():
            checkin_tree.delete(item)
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT b.BookingID, CONCAT(g.FirstName, ' ', g.LastName), b.RoomNo, 
                           b.ArrivalDate, b.DepartureDate, b.Status
                    FROM BOOKING b
                    JOIN GUEST g ON b.GuestID = g.GuestID
                    WHERE b.Status = 'Confirmed'
                    ORDER BY b.ArrivalDate ASC
                """)
                
                rows = cursor.fetchall()
                if not rows:
                    messagebox.showinfo("Info", "No confirmed bookings available for check-in")
                
                for row in rows:
                    checkin_tree.insert("", tk.END, values=row)
                    
            except Exception as e:
                messagebox.showerror("Error", "Failed to load bookings: " + str(e))
            finally:
                conn.close()
    
    def perform_check_in():
        selected = checkin_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a booking to check in")
            return
        
        booking_id = checkin_tree.item(selected[0])['values'][0]
        guest_name = checkin_tree.item(selected[0])['values'][1]
        room_no = checkin_tree.item(selected[0])['values'][2]
        
        if messagebox.askyesno("Confirm Check-In", "Check-in " + guest_name + " to Room " + str(room_no) + "?"):
            conn = get_db_connection()
            if conn:
                try:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE BOOKING SET Status = 'Checked-In' WHERE BookingID = %s", (booking_id,))
                    cursor.execute("UPDATE ROOM SET RoomStatus = 'Occupied' WHERE RoomNo = %s", (room_no,))
                    conn.commit()
                    messagebox.showinfo("Success", "Check-in completed for " + guest_name + "!")
                    load_checkin_bookings()
                except Exception as e:
                    messagebox.showerror("Error", "Check-in failed: " + str(e))
                    conn.rollback()
                finally:
                    conn.close()
    
    button_frame1 = tk.Frame(checkin_frame, bg='#f0f0f0')
    button_frame1.pack(fill='x', padx=10, pady=10)
    
    tk.Button(button_frame1, text="Check-In Selected", command=perform_check_in,
             bg="#4CAF50", fg="white", font=('Segoe UI', 11, 'bold')).pack(side='left', padx=5)
    
    tk.Button(button_frame1, text="Refresh", command=load_checkin_bookings,
             bg="#2196F3", fg="white", font=('Segoe UI', 11, 'bold')).pack(side='left', padx=5)
    
    load_checkin_bookings()
    
    # ==================== CHECK-OUT TAB ====================
    checkout_frame = tk.Frame(notebook, bg='#f0f0f0')
    notebook.add(checkout_frame, text="Check-Out")
    
    tk.Label(checkout_frame, text="Check-Out Bookings (Status: Checked-In)", font=('Segoe UI', 12, 'bold'), 
            bg='#f0f0f0').pack(anchor='w', padx=10, pady=5)
    
    frame2 = tk.Frame(checkout_frame, bg='#f0f0f0')
    frame2.pack(fill='both', expand=True, padx=10, pady=10)
    
    checkout_tree = ttk.Treeview(frame2, columns=columns, show="headings", height=15)
    
    for col in columns:
        checkout_tree.heading(col, text=col)
        checkout_tree.column(col, width=100, anchor="center")
    
    v_scroll2 = ttk.Scrollbar(frame2, orient="vertical", command=checkout_tree.yview)
    h_scroll2 = ttk.Scrollbar(frame2, orient="horizontal", command=checkout_tree.xview)
    checkout_tree.configure(yscrollcommand=v_scroll2.set, xscrollcommand=h_scroll2.set)
    checkout_tree.pack(side="left", fill="both", expand=True)
    v_scroll2.pack(side="right", fill="y")
    h_scroll2.pack(side="bottom", fill="x")
    
    def load_checkout_bookings():
        for item in checkout_tree.get_children():
            checkout_tree.delete(item)
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT b.BookingID, CONCAT(g.FirstName, ' ', g.LastName), b.RoomNo, 
                           b.ArrivalDate, b.DepartureDate, b.Status
                    FROM BOOKING b
                    JOIN GUEST g ON b.GuestID = g.GuestID
                    WHERE b.Status = 'Checked-In'
                    ORDER BY b.DepartureDate ASC
                """)
                
                rows = cursor.fetchall()
                if not rows:
                    messagebox.showinfo("Info", "No checked-in bookings available for check-out")
                
                for row in rows:
                    checkout_tree.insert("", tk.END, values=row)
                    
            except Exception as e:
                messagebox.showerror("Error", "Failed to load bookings: " + str(e))
            finally:
                conn.close()
    
    def perform_check_out():
        selected = checkout_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a booking to check out")
            return
        
        booking_id = checkout_tree.item(selected[0])['values'][0]
        guest_name = checkout_tree.item(selected[0])['values'][1]
        room_no = checkout_tree.item(selected[0])['values'][2]
        
        if messagebox.askyesno("Confirm Check-Out", "Check-out " + guest_name + " from Room " + str(room_no) + "?"):
            conn = get_db_connection()
            if conn:
                try:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE BOOKING SET Status = 'Checked-Out' WHERE BookingID = %s", (booking_id,))
                    cursor.execute("UPDATE ROOM SET RoomStatus = 'Cleaning' WHERE RoomNo = %s", (room_no,))
                    conn.commit()
                    messagebox.showinfo("Success", "Check-out completed for " + guest_name + "!")
                    load_checkout_bookings()
                except Exception as e:
                    messagebox.showerror("Error", "Check-out failed: " + str(e))
                    conn.rollback()
                finally:
                    conn.close()
    
    button_frame2 = tk.Frame(checkout_frame, bg='#f0f0f0')
    button_frame2.pack(fill='x', padx=10, pady=10)
    
    tk.Button(button_frame2, text="Check-Out Selected", command=perform_check_out,
             bg="#f44336", fg="white", font=('Segoe UI', 11, 'bold')).pack(side='left', padx=5)
    
    tk.Button(button_frame2, text="Refresh", command=load_checkout_bookings,
             bg="#2196F3", fg="white", font=('Segoe UI', 11, 'bold')).pack(side='left', padx=5)
    
    load_checkout_bookings()