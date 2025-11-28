
import tkinter as tk
from tkinter import ttk, messagebox
from database import get_db_connection
from utils import center_window

def payment_management_window(root):
    """Payment management window"""
    win = tk.Toplevel(root)
    win.title("Payment Management")
    win.configure(bg='#f0f0f0')
    center_window(win, 1000, 500)
    
    tk.Label(win, text="Pending Payments", font=('Segoe UI', 14, 'bold'), 
            bg="#f0f0f0").pack(anchor='w', padx=10, pady=10)
    
    # Create treeview
    frame = tk.Frame(win)
    frame.pack(fill='both', expand=True, padx=10, pady=10)
    
    columns = ("BookingID", "Guest Name", "RoomNo", "Total Amount", "Arrival", "Departure", "Status")
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)
    
    widths = [80, 150, 80, 100, 100, 100, 100]
    for idx, col in enumerate(columns):
        tree.heading(col, text=col)
        tree.column(col, width=widths[idx], anchor="center")
    
    v_scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=v_scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    v_scroll.pack(side="right", fill="y")
    
    def load_pending_payments():
        for item in tree.get_children():
            tree.delete(item)
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT b.BookingID, CONCAT(g.FirstName, ' ', g.LastName), b.RoomNo,
                           b.TotalAmount, b.ArrivalDate, b.DepartureDate, b.Status
                    FROM BOOKING b
                    JOIN GUEST g ON b.GuestID = g.GuestID
                    WHERE b.PaymentStatus = 'Pending' AND b.Status IN ('Confirmed', 'Checked-In')
                    ORDER BY b.ArrivalDate
                """)
                
                for row in cursor.fetchall():
                    tree.insert("", tk.END, values=row)
                    
                if not tree.get_children():
                    messagebox.showinfo("Info", "No pending payments found")
                    
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load payments: {e}")
            finally:
                conn.close()
    
    def receive_payment():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a booking to receive payment")
            return
        
        booking_data = tree.item(selected[0])['values']
        booking_id = booking_data[0]
        guest_name = booking_data[1]
        amount = booking_data[3]
        
        # Payment dialog
        payment_win = tk.Toplevel(win)
        payment_win.title(f"Receive Payment - Booking #{booking_id}")
        payment_win.configure(bg='#f0f0f0')
        center_window(payment_win, 400, 300)
        payment_win.grab_set()
        
        tk.Label(payment_win, text=f"Booking ID: {booking_id}", 
                font=('Segoe UI', 12), bg="#f0f0f0").pack(pady=10)
        tk.Label(payment_win, text=f"Guest: {guest_name}", 
                font=('Segoe UI', 12), bg="#f0f0f0").pack(pady=5)
        tk.Label(payment_win, text=f"Amount Due: ${amount}", 
                font=('Segoe UI', 14, 'bold'), bg="#f0f0f0", fg="#2196F3").pack(pady=10)
        
        tk.Label(payment_win, text="Payment Method:", 
                font=('Segoe UI', 11), bg="#f0f0f0").pack(pady=5)
        method_var = tk.StringVar(value="Cash")
        method_combo = ttk.Combobox(payment_win, textvariable=method_var,
                    values=["Cash", "Credit Card", "Debit Card", "Online", "Bank Transfer"],
                    font=('Segoe UI', 11), width=20, state="readonly")
        method_combo.pack(pady=5)
        
        tk.Label(payment_win, text="Transaction ID (if applicable):", 
                font=('Segoe UI', 11), bg="#f0f0f0").pack(pady=5)
        trans_id = tk.Entry(payment_win, font=('Segoe UI', 11), width=30)
        trans_id.pack(pady=5)
        
        tk.Label(payment_win, text="Amount Paid:", 
                font=('Segoe UI', 11), bg="#f0f0f0").pack(pady=5)
        amount_paid = tk.Entry(payment_win, font=('Segoe UI', 11), width=30)
        amount_paid.insert(0, str(amount))
        amount_paid.pack(pady=5)
        
        def process_payment():
            paid_amount = amount_paid.get()
            if not paid_amount or float(paid_amount) <= 0:
                messagebox.showerror("Error", "Please enter a valid payment amount")
                return
                
            conn = get_db_connection()
            if conn:
                try:
                    cursor = conn.cursor()
                    
                    cursor.execute("UPDATE BOOKING SET PaymentStatus = 'Paid' WHERE BookingID = %s", (booking_id,))
                    
                    cursor.execute("""
                        INSERT INTO PAYMENT (BookingID, Amount, PaymentMethod, TransactionID, Status)
                        VALUES (%s, %s, %s, %s, 'Completed')
                    """, (booking_id, paid_amount, method_var.get(), trans_id.get().strip() or None))
                    
                    conn.commit()
                    messagebox.showinfo("Success", f"Payment of ${paid_amount} recorded successfully!\nBooking ID: {booking_id}")
                    payment_win.destroy()
                    load_pending_payments()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Payment processing failed: {e}")
                    conn.rollback()
                finally:
                    conn.close()
        
        btn_frame = tk.Frame(payment_win, bg="#f0f0f0")
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Confirm Payment", command=process_payment,
                 bg="#4CAF50", fg="white", font=('Segoe UI', 11, 'bold'),
                 width=15).pack(side='left', padx=10)
                 
        tk.Button(btn_frame, text="Cancel", command=payment_win.destroy,
                 bg="#f44336", fg="white", font=('Segoe UI', 11, 'bold'),
                 width=15).pack(side='left', padx=10)
    
    btn_frame = tk.Frame(win, bg="#f0f0f0")
    btn_frame.pack(pady=10)
    
    tk.Button(btn_frame, text="Receive Payment", command=receive_payment,
             bg="#4CAF50", fg="white", font=('Segoe UI', 11, 'bold'),
             width=15).pack(side='left', padx=10)
             
    tk.Button(btn_frame, text="Refresh", command=load_pending_payments,
             bg="#2196F3", fg="white", font=('Segoe UI', 11, 'bold'),
             width=15).pack(side='left', padx=10)
    
    load_pending_payments()