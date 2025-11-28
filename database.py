
import mysql.connector
from tkinter import messagebox
from config import DB_CONFIG
import hashlib

def get_db_connection():
    """Create and return database connection"""
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database'],
            autocommit=False
        )
        return conn
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Failed to connect: {err}")
        return None

def initialize_database():
    """Initialize all database tables with sample data"""
    conn = get_db_connection()
    if not conn:
        return None
    
    cursor = conn.cursor()
    
    try:
        # Create STAFF table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS STAFF (
            StaffID INT AUTO_INCREMENT PRIMARY KEY,
            Username VARCHAR(50) UNIQUE NOT NULL,
            PasswordHash VARCHAR(255) NOT NULL,
            FullName VARCHAR(100) NOT NULL,
            Role ENUM('Admin', 'Receptionist', 'Manager') DEFAULT 'Receptionist',
            Email VARCHAR(100),
            Phone VARCHAR(15),
            IsActive BOOLEAN DEFAULT TRUE,
            CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")

        # Create GUEST table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS GUEST (
            GuestID INT AUTO_INCREMENT PRIMARY KEY,
            FirstName VARCHAR(100) NOT NULL,
            LastName VARCHAR(100) NOT NULL,
            DOB DATE,
            PhoneNo VARCHAR(15),
            Email VARCHAR(100) UNIQUE,
            Address TEXT,
            IDType VARCHAR(50),
            IDNumber VARCHAR(100),
            CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")

        # Create ROOM table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS ROOM (
            RoomNo INT PRIMARY KEY,
            RoomType VARCHAR(50) NOT NULL,
            Occupancy INT NOT NULL,
            PricePerNight DECIMAL(10,2) NOT NULL,
            Amenities TEXT,
            RoomStatus ENUM('Available', 'Occupied', 'Maintenance', 'Cleaning') DEFAULT 'Available',
            Floor INT,
            CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")

        # Create BOOKING table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS BOOKING (
            BookingID INT AUTO_INCREMENT PRIMARY KEY,
            GuestID INT,
            RoomNo INT,
            BookingDate DATE NOT NULL,
            ArrivalDate DATE NOT NULL,
            DepartureDate DATE NOT NULL,
            TotalAmount DECIMAL(10,2),
            Status ENUM('Confirmed', 'Checked-In', 'Checked-Out', 'Cancelled') DEFAULT 'Confirmed',
            PaymentStatus ENUM('Pending', 'Paid', 'Refunded') DEFAULT 'Pending',
            SpecialRequests TEXT,
            FOREIGN KEY (GuestID) REFERENCES GUEST(GuestID) ON DELETE CASCADE,
            FOREIGN KEY (RoomNo) REFERENCES ROOM(RoomNo)
        )""")

        # Create PAYMENT table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS PAYMENT (
            PaymentID INT AUTO_INCREMENT PRIMARY KEY,
            BookingID INT,
            Amount DECIMAL(10,2) NOT NULL,
            PaymentDate TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PaymentMethod ENUM('Cash', 'Credit Card', 'Debit Card', 'Online') DEFAULT 'Cash',
            TransactionID VARCHAR(100),
            Status ENUM('Completed', 'Failed', 'Pending') DEFAULT 'Completed',
            FOREIGN KEY (BookingID) REFERENCES BOOKING(BookingID) ON DELETE CASCADE
        )""")

        # Insert default admin user
        cursor.execute("SELECT COUNT(*) FROM STAFF WHERE Username = 'admin'")
        if cursor.fetchone()[0] == 0:
            default_password = hashlib.sha256("admin123".encode()).hexdigest()
            cursor.execute(
                "INSERT INTO STAFF (Username, PasswordHash, FullName, Role) VALUES (%s, %s, %s, %s)",
                ('admin', default_password, 'System Administrator', 'Admin')
            )

        # Insert sample rooms
        cursor.execute("SELECT COUNT(*) FROM ROOM")
        if cursor.fetchone()[0] == 0:
            sample_rooms = [
                (101, 'Single', 1, 99.99, 'WiFi, TV, AC, Mini Fridge', 1, 'Available'),
                (102, 'Double', 2, 149.99, 'WiFi, TV, AC, Mini Bar, Sea View', 1, 'Available'),
                (103, 'Deluxe', 2, 199.99, 'WiFi, Smart TV, AC, Mini Bar, Balcony', 1, 'Available'),
                (201, 'Double', 2, 159.99, 'WiFi, TV, AC, Mini Bar, City View', 2, 'Available'),
                (202, 'Suite', 4, 299.99, 'WiFi, Smart TV, AC, Mini Bar, Jacuzzi', 2, 'Available'),
                (301, 'Executive', 2, 249.99, 'WiFi, Smart TV, AC, Mini Bar, Balcony', 3, 'Available'),
                (302, 'Presidential', 4, 499.99, 'WiFi, Smart TV, AC, Mini Bar, Jacuzzi, Dining', 3, 'Available')
            ]
            cursor.executemany(
                "INSERT INTO ROOM (RoomNo, RoomType, Occupancy, PricePerNight, Amenities, Floor, RoomStatus) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                sample_rooms
            )

        # Insert sample guests
        cursor.execute("SELECT COUNT(*) FROM GUEST")
        if cursor.fetchone()[0] == 0:
            sample_guests = [
                ('John', 'Doe', '1985-05-15', '1234567890', 'john.doe@email.com', '123 Main St', 'Passport', 'AB123456'),
                ('Jane', 'Smith', '1990-08-22', '0987654321', 'jane.smith@email.com', '456 Oak Ave', 'Driver License', 'DL789012'),
                ('Mike', 'Johnson', '1978-12-10', '1122334455', 'mike.johnson@email.com', '789 Pine Rd', 'National ID', 'NI345678')
            ]
            cursor.executemany(
                "INSERT INTO GUEST (FirstName, LastName, DOB, PhoneNo, Email, Address, IDType, IDNumber) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                sample_guests
            )

        conn.commit()
        print("✓ Database initialized successfully!")
        return conn
        
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Failed to initialize: {err}")
        conn.rollback()
        return None
    finally:
        cursor.close()
