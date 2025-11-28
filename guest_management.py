# ============================================================================
# FILE 5: guest_management.py (COMPLETE)
# Guest-related operations
# ============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
from database import get_db_connection
from utils import center_window, styled_label, styled_entry, styled_button, validate_email, validate_phone

def show_all_guests(root):
    """Display all guests in treeview"""
    win = tk.Toplevel(root)
    win.title("All Guests")
    center_window(win, 1000, 500)

    # Create treeview
    frame = tk.Frame(win)
    frame.pack(fill='both', expand=True, padx=10, pady=10)
    
    columns = ("GuestID", "FirstName", "LastName", "PhoneNo", "Email", "Address")
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)
    
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120, anchor="center")
    
    # Scrollbars
    v_scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    h_scroll = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
    
    tree.pack(side="left", fill="both", expand=True)
    v_scroll.pack(side="right", fill="y")
    h_scroll.pack(side="bottom", fill="x")

    # Load data
    def load_guests():
        for item in tree.get_children():
            tree.delete(item)
            
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT GuestID, FirstName, LastName, PhoneNo, Email, Address FROM GUEST")
                for row in cursor.fetchall():
                    tree.insert("", tk.END, values=row)
            except Exception as e:
                messagebox.showerror("Error", "Failed to load guests: " + str(e))
            finally:
                conn.close()
    
    load_guests()
    
    # Button frame
    button_frame = tk.Frame(win, bg='#f0f0f0')
    button_frame.pack(fill='x', padx=10, pady=10)
    
    def delete_guest():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a guest to delete")
            return
        
        guest_data = tree.item(selected[0])['values']
        guest_id = guest_data[0]
        guest_name = guest_data[1] + " " + guest_data[2]
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete " + guest_name + "?"):
            conn = get_db_connection()
            if conn:
                try:
                    cursor = conn.cursor()
                    
                    # Check if guest has bookings
                    cursor.execute("SELECT COUNT(*) FROM BOOKING WHERE GuestID = %s", (guest_id,))
                    booking_count = cursor.fetchone()[0]
                    
                    if booking_count > 0:
                        messagebox.showwarning("Cannot Delete", "Guest has " + str(booking_count) + " booking(s). Cannot delete.")
                        return
                    
                    cursor.execute("DELETE FROM GUEST WHERE GuestID = %s", (guest_id,))
                    conn.commit()
                    messagebox.showinfo("Success", "Guest deleted successfully!")
                    load_guests()
                except Exception as e:
                    messagebox.showerror("Error", "Failed to delete guest: " + str(e))
                    conn.rollback()
                finally:
                    conn.close()
    
    def edit_guest():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a guest to edit")
            return
        
        guest_data = tree.item(selected[0])['values']
        guest_id = guest_data[0]
        
        edit_win = tk.Toplevel(root)
        edit_win.title("Edit Guest")
        edit_win.configure(bg='#f0f0f0')
        center_window(edit_win, 500, 450)
        
        tk.Label(edit_win, text="Edit Guest Information", font=('Segoe UI', 12, 'bold'), 
                bg="#f0f0f0").grid(row=0, column=0, columnspan=2, pady=10, sticky='w', padx=10)
        
        styled_label(edit_win, "First Name *", 1, 0)
        fname = styled_entry(edit_win, 1, 1)
        fname.insert(0, guest_data[1])
        
        styled_label(edit_win, "Last Name *", 2, 0)
        lname = styled_entry(edit_win, 2, 1)
        lname.insert(0, guest_data[2])
        
        styled_label(edit_win, "Phone No *", 3, 0)
        phone = styled_entry(edit_win, 3, 1)
        phone.insert(0, guest_data[3])
        
        styled_label(edit_win, "Email *", 4, 0)
        email = styled_entry(edit_win, 4, 1)
        email.insert(0, guest_data[4])
        
        styled_label(edit_win, "Address", 5, 0)
        address = tk.Text(edit_win, font=('Segoe UI', 11), width=30, height=3)
        address.grid(row=5, column=1, padx=10, pady=5)
        address.insert("1.0", guest_data[5] if guest_data[5] else "")
        
        def update():
            if not fname.get() or not lname.get():
                messagebox.showerror("Error", "First Name and Last Name are required")
                return
            
            if not validate_phone(phone.get()):
                messagebox.showerror("Error", "Please enter a valid phone number")
                return
            
            if not validate_email(email.get()):
                messagebox.showerror("Error", "Please enter a valid email address")
                return
            
            conn = get_db_connection()
            if not conn:
                return
                
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE GUEST 
                    SET FirstName = %s, LastName = %s, PhoneNo = %s, Email = %s, Address = %s
                    WHERE GuestID = %s
                """, (fname.get(), lname.get(), phone.get(), email.get(), 
                      address.get("1.0", tk.END).strip(), guest_id))
                
                conn.commit()
                messagebox.showinfo("Success", "Guest updated successfully!")
                edit_win.destroy()
                load_guests()
            except Exception as e:
                messagebox.showerror("Error", "Failed to update guest: " + str(e))
            finally:
                conn.close()
        
        styled_button(edit_win, "Update Guest", update, 6)
    
    tk.Button(button_frame, text="Add Guest", command=lambda: add_guest_window(root, load_guests),
             bg="#4CAF50", fg="white", font=('Segoe UI', 10, 'bold')).pack(side='left', padx=5)
    
    tk.Button(button_frame, text="Edit Guest", command=edit_guest,
             bg="#2196F3", fg="white", font=('Segoe UI', 10, 'bold')).pack(side='left', padx=5)
    
    tk.Button(button_frame, text="Delete Guest", command=delete_guest,
             bg="#f44336", fg="white", font=('Segoe UI', 10, 'bold')).pack(side='left', padx=5)
    
    tk.Button(button_frame, text="Refresh", command=load_guests,
             bg="#FF9800", fg="white", font=('Segoe UI', 10, 'bold')).pack(side='left', padx=5)

def add_guest_window(root, callback=None):
    """Open add guest window"""
    win = tk.Toplevel(root)
    win.title("Add Guest")
    win.configure(bg='#f0f0f0')
    center_window(win, 500, 450)
    
    # Header
    tk.Label(win, text="Personal Information", font=('Segoe UI', 12, 'bold'), 
            bg="#f0f0f0").grid(row=0, column=0, columnspan=2, pady=10, sticky='w', padx=10)
    
    # Form fields
    styled_label(win, "First Name *", 1, 0)
    fname = styled_entry(win, 1, 1)
    
    styled_label(win, "Last Name *", 2, 0)
    lname = styled_entry(win, 2, 1)
    
    styled_label(win, "Phone No *", 3, 0)
    phone = styled_entry(win, 3, 1)
    
    styled_label(win, "Email *", 4, 0)
    email = styled_entry(win, 4, 1)
    
    styled_label(win, "Address", 5, 0)
    address = tk.Text(win, font=('Segoe UI', 11), width=30, height=3)
    address.grid(row=5, column=1, padx=10, pady=5)
    
    def submit():
        # Validation
        if not fname.get() or not lname.get():
            messagebox.showerror("Error", "First Name and Last Name are required")
            return
        
        if not validate_phone(phone.get()):
            messagebox.showerror("Error", "Please enter a valid phone number")
            return
        
        if not validate_email(email.get()):
            messagebox.showerror("Error", "Please enter a valid email address")
            return
        
        conn = get_db_connection()
        if not conn:
            return
            
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO GUEST (FirstName, LastName, PhoneNo, Email, Address)
                VALUES (%s, %s, %s, %s, %s)
            """, (fname.get(), lname.get(), phone.get(), email.get(), 
                  address.get("1.0", tk.END).strip()))
            
            conn.commit()
            guest_id = cursor.lastrowid
            messagebox.showinfo("Success", "Guest added successfully!\nGuest ID: " + str(guest_id))
            win.destroy()
            if callback:
                callback()
        except Exception as e:
            messagebox.showerror("Error", "Failed to add guest: " + str(e))
        finally:
            conn.close()
    
    styled_button(win, "Add Guest", submit, 6)

def remove_guest_window(root):
    """Remove guest by ID - standalone window"""
    win = tk.Toplevel(root)
    win.title("Remove Guest")
    win.configure(bg='#f0f0f0')
    center_window(win, 400, 250)
    
    tk.Label(win, text="Remove Guest", font=('Segoe UI', 14, 'bold'), 
            bg='#f0f0f0').pack(pady=20)
    
    # Create frame for form (using grid)
    form_frame = tk.Frame(win, bg='#f0f0f0')
    form_frame.pack(padx=20, pady=10)
    
    tk.Label(form_frame, text="Guest ID to Remove *", font=('Segoe UI', 11), 
            bg="#f0f0f0").grid(row=0, column=0, sticky='w', pady=5)
    
    guest_id_entry = tk.Entry(form_frame, font=('Segoe UI', 11), width=25)
    guest_id_entry.grid(row=0, column=1, pady=5, padx=10)
    
    def delete():
        guest_id = guest_id_entry.get()
        if not guest_id:
            messagebox.showerror("Error", "Please enter a Guest ID")
            return
        
        conn = get_db_connection()
        if not conn:
            return
        
        try:
            cursor = conn.cursor()
            
            # Get guest details
            cursor.execute("SELECT FirstName, LastName FROM GUEST WHERE GuestID = %s", (guest_id,))
            result = cursor.fetchone()
            
            if not result:
                messagebox.showerror("Error", "Guest not found.")
                return
            
            guest_name = result[0] + " " + result[1]
            
            # Check if guest has bookings
            cursor.execute("SELECT COUNT(*) FROM BOOKING WHERE GuestID = %s", (guest_id,))
            booking_count = cursor.fetchone()[0]
            
            if booking_count > 0:
                messagebox.showwarning("Cannot Delete", "Guest has " + str(booking_count) + " booking(s). Cannot delete.")
                return
            
            if messagebox.askyesno("Confirm", "Delete guest " + guest_name + "?"):
                cursor.execute("DELETE FROM GUEST WHERE GuestID = %s", (guest_id,))
                conn.commit()
                messagebox.showinfo("Success", "Guest deleted successfully!")
                win.destroy()
        
        except Exception as e:
            messagebox.showerror("Error", "Failed to delete guest: " + str(e))
            conn.rollback()
        finally:
            conn.close()
    
    tk.Button(win, text="Delete Guest", command=delete,
             bg="#f44336", fg="white", font=('Segoe UI', 11, 'bold'),
             width=20).pack(pady=20)