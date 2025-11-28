
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from tkcalendar import DateEntry
from database import get_db_connection
from utils import center_window, styled_label, styled_entry

def show_all_bookings(root):
    """Display all bookings"""
    win = tk.Toplevel(root)
    win.title("All Bookings")
    center_window(win, 1200, 500)

    frame = tk.Frame(win)
    frame.pack(fill='both', expand=True, padx=10, pady=10)
    
    columns = ("BookingID", "GuestID", "RoomNo", "ArrivalDate", "DepartureDate", "TotalAmount", "Status", "PaymentStatus")
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)
    
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100, anchor="center")
    
    v_scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=v_scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    v_scroll.pack(side="right", fill="y")

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT BookingID, GuestID, RoomNo, ArrivalDate, DepartureDate, 
                       TotalAmount, Status, PaymentStatus 
                FROM BOOKING
            """)
            for row in cursor.fetchall():
                tree.insert("", tk.END, values=row)
        except Exception as e:
            messagebox.showerror("Error", "Failed to load bookings: " + str(e))
        finally:
            conn.close()

def remove_booking_window(root):
    """Remove booking by ID"""
    win = tk.Toplevel(root)
    win.title("Remove Booking")
    center_window(win, 400, 200)

    styled_label(win, "Booking ID to Remove", 0, 0)
    booking_id_entry = styled_entry(win, 0, 1)

    def delete():
        booking_id = booking_id_entry.get()
        if not booking_id:
            messagebox.showerror("Error", "Please enter a Booking ID")
            return

        conn = get_db_connection()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            
            # Get booking details
            cursor.execute("SELECT GuestID, RoomNo FROM BOOKING WHERE BookingID = %s", (booking_id,))
            result = cursor.fetchone()

            if not result:
                messagebox.showerror("Error", "Booking not found.")
                return

            guest_id, room_no = result

            if messagebox.askyesno("Confirm", "Delete booking ID " + str(booking_id) + "?"):
                # Delete booking
                cursor.execute("DELETE FROM BOOKING WHERE BookingID = %s", (booking_id,))
                
                # Update room status to Available
                cursor.execute("UPDATE ROOM SET RoomStatus = 'Available' WHERE RoomNo = %s", (room_no,))
                
                conn.commit()
                messagebox.showinfo("Success", "Booking deleted successfully!")
                win.destroy()

        except Exception as e:
            messagebox.showerror("Error", "Failed to delete booking: " + str(e))
            conn.rollback()
        finally:
            conn.close()

    from utils import styled_button
    styled_button(win, "Delete Booking", delete, 1)

def make_booking_window(root):
    """Create new booking"""
    win = tk.Toplevel(root)
    win.title("Make Booking")
    win.configure(bg='#f0f0f0')
    center_window(win, 600, 650)
    win.grid_columnconfigure(1, weight=1)
    
    # Guest Selection
    styled_label(win, "Search Guest *", 0, 0)
    guest_var = tk.StringVar()
    
    guest_listbox = tk.Listbox(win, height=4, font=('Segoe UI', 10))
    guest_listbox.grid(row=1, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
    
    selected_guest_id = tk.StringVar()
    
    def search_guests(*args):
        search_term = guest_var.get()
        guest_listbox.delete(0, tk.END)
        
        if len(search_term) < 2:
            return
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT GuestID, FirstName, LastName, Email, PhoneNo FROM GUEST 
                    WHERE FirstName LIKE %s OR LastName LIKE %s OR Email LIKE %s OR PhoneNo LIKE %s
                    LIMIT 10
                """, ("%" + search_term + "%", "%" + search_term + "%", "%" + search_term + "%", "%" + search_term + "%"))
                
                for guest in cursor.fetchall():
                    guest_info = str(guest[0]) + ": " + guest[1] + " " + guest[2] + " | " + guest[3] + " | " + guest[4]
                    guest_listbox.insert(tk.END, guest_info)
                    
            except Exception as e:
                messagebox.showerror("Error", "Search failed: " + str(e))
            finally:
                conn.close()
    
    def select_guest(event):
        selection = guest_listbox.curselection()
        if selection:
            selected_text = guest_listbox.get(selection[0])
            guest_id = selected_text.split(':')[0]
            selected_guest_id.set(guest_id)
            guest_var.set(selected_text)
            guest_listbox.delete(0, tk.END)
            messagebox.showinfo("Guest Selected", "Guest ID " + str(guest_id) + " selected")
    
    guest_entry = styled_entry(win, 0, 1, textvariable=guest_var)
    guest_var.trace('w', search_guests)
    guest_listbox.bind('<<ListboxSelect>>', select_guest)
    
    # Date Selection
    styled_label(win, "Arrival Date *", 2, 0)
    arrival_frame = tk.Frame(win, bg='#f0f0f0')
    arrival_frame.grid(row=2, column=1, padx=10, pady=5, sticky='w')
    arrival_date = DateEntry(arrival_frame, width=27, background='darkblue', 
                           foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
    arrival_date.pack()
    
    styled_label(win, "Departure Date *", 3, 0)
    departure_frame = tk.Frame(win, bg='#f0f0f0')
    departure_frame.grid(row=3, column=1, padx=10, pady=5, sticky='w')
    departure_date = DateEntry(departure_frame, width=27, background='darkblue', 
                             foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
    departure_date.pack()
    
    styled_label(win, "Room Type", 4, 0)
    room_type_var = tk.StringVar()
    room_type_combo = ttk.Combobox(win, textvariable=room_type_var,
                                  values=["Any", "Single", "Double", "Deluxe", "Suite", "Executive", "Presidential"], 
                                  font=('Segoe UI', 11), width=27)
    room_type_combo.grid(row=4, column=1, padx=10, pady=5)
    room_type_combo.set("Any")
    
    # Available rooms treeview
    tree_frame = tk.Frame(win)
    tree_frame.grid(row=5, column=0, columnspan=2, padx=10, pady=5, sticky='nsew')
    win.grid_rowconfigure(5, weight=1)
    
    available_rooms_tree = ttk.Treeview(tree_frame, columns=("RoomNo", "RoomType", "Price", "Occupancy", "Floor"), 
                                       show="headings", height=8)
    
    available_rooms_tree.heading("RoomNo", text="Room No")
    available_rooms_tree.heading("RoomType", text="Room Type")
    available_rooms_tree.heading("Price", text="Price/Night")
    available_rooms_tree.heading("Occupancy", text="Occupancy")
    available_rooms_tree.heading("Floor", text="Floor")
    
    available_rooms_tree.column("RoomNo", width=80)
    available_rooms_tree.column("RoomType", width=100)
    available_rooms_tree.column("Price", width=100)
    available_rooms_tree.column("Occupancy", width=80)
    available_rooms_tree.column("Floor", width=60)
    
    tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=available_rooms_tree.yview)
    available_rooms_tree.configure(yscrollcommand=tree_scroll.set)
    
    available_rooms_tree.pack(side="left", fill="both", expand=True)
    tree_scroll.pack(side="right", fill="y")
    
    def search_available_rooms():
        if not arrival_date.get_date() or not departure_date.get_date():
            messagebox.showerror("Error", "Please select both arrival and departure dates")
            return
            
        if arrival_date.get_date() >= departure_date.get_date():
            messagebox.showerror("Error", "Departure date must be after arrival date")
            return
        
        available_rooms_tree.delete(*available_rooms_tree.get_children())
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                query = """
                    SELECT r.RoomNo, r.RoomType, r.PricePerNight, r.Occupancy, r.Floor
                    FROM ROOM r
                    WHERE r.RoomStatus = 'Available'
                    AND r.RoomNo NOT IN (
                        SELECT b.RoomNo FROM BOOKING b
                        WHERE b.Status IN ('Confirmed', 'Checked-In')
                        AND NOT (b.DepartureDate <= %s OR b.ArrivalDate >= %s)
                    )
                """
                params = [arrival_date.get_date(), departure_date.get_date()]
                
                if room_type_var.get() != "Any":
                    query += " AND r.RoomType = %s"
                    params.append(room_type_var.get())
                
                cursor.execute(query, params)
                
                for room in cursor.fetchall():
                    available_rooms_tree.insert("", tk.END, values=room)
                    
                if available_rooms_tree.get_children():
                    room_count = len(available_rooms_tree.get_children())
                    messagebox.showinfo("Success", "Found " + str(room_count) + " available rooms")
                else:
                    messagebox.showinfo("Info", "No available rooms found for the selected criteria")
                    
            except Exception as e:
                messagebox.showerror("Error", "Search failed: " + str(e))
            finally:
                conn.close()
    
    search_btn = tk.Button(win, text="Search Available Rooms", command=search_available_rooms,
                          bg="#2196F3", fg="white", font=('Segoe UI', 11, 'bold'))
    search_btn.grid(row=6, column=0, columnspan=2, pady=10, padx=10, sticky='ew')
    
    styled_label(win, "Special Requests", 7, 0)
    special_requests = tk.Text(win, font=('Segoe UI', 11), width=30, height=3)
    special_requests.grid(row=7, column=1, padx=10, pady=5, sticky='ew')
    
    def create_booking():
        if not selected_guest_id.get():
            messagebox.showerror("Error", "Please select a guest")
            return
            
        selected_room = available_rooms_tree.selection()
        if not selected_room:
            messagebox.showerror("Error", "Please select a room from the available rooms list")
            return
        
        room_data = available_rooms_tree.item(selected_room[0])['values']
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Calculate total amount
            nights = (departure_date.get_date() - arrival_date.get_date()).days
            if nights <= 0:
                messagebox.showerror("Error", "Invalid date range")
                return
                
            total_amount = nights * float(room_data[2])
            
            cursor.execute("""
                INSERT INTO BOOKING (GuestID, RoomNo, BookingDate, ArrivalDate, DepartureDate, TotalAmount, SpecialRequests)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (selected_guest_id.get(), room_data[0], date.today(), arrival_date.get_date(), 
                  departure_date.get_date(), total_amount, special_requests.get("1.0", tk.END).strip()))
            
            # Update room status
            cursor.execute("UPDATE ROOM SET RoomStatus = 'Occupied' WHERE RoomNo = %s", (room_data[0],))
            
            conn.commit()
            booking_id = cursor.lastrowid
            msg = "Booking created successfully!\nBooking ID: " + str(booking_id) + "\nTotal Amount: $" + str(round(total_amount, 2)) + " for " + str(nights) + " nights"
            messagebox.showinfo("Success", msg)
            win.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", "Booking failed: " + str(e))
            if conn:
                conn.rollback()
        finally:
            if conn:
                conn.close()
    
    book_btn = tk.Button(win, text="Create Booking", command=create_booking,
                        bg="#4CAF50", fg="white", font=('Segoe UI', 12, 'bold'))
    book_btn.grid(row=8, column=0, columnspan=2, pady=10, padx=10, sticky='ew')