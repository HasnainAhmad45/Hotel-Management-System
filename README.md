# 🏨 Hotel Management System v2.0

A comprehensive, production-ready hotel management system built with Python and Tkinter, featuring advanced security, database management, and user-friendly GUI.

## ✨ Features

### Core Functionality
- **Guest Management**: Add, search, view, and manage guest information with validation
- **Room Management**: Add rooms, track status, manage amenities and pricing
- **Booking System**: Create bookings with date validation, room availability checking, and conflict prevention
- **Payment Processing**: Handle multiple payment methods with transaction tracking
- **Check-In/Check-Out**: Streamlined guest arrival and departure management
- **Dashboard**: Real-time metrics and analytics for hotel operations

### Security Features
- ✅ Bcrypt password hashing (not SHA-256)
- ✅ Login attempt limiting (3 attempts)
- ✅ Account lockout protection
- ✅ Session management
- ✅ Audit trail for all actions
- ✅ Role-based access control (Admin, Manager, Receptionist)
- ✅ No hardcoded credentials

### Technical Features
- ✅ MySQL connection pooling
- ✅ Transaction management with rollback
- ✅ SQL injection protection (parameterized queries)
- ✅ Race condition prevention (row locking)
- ✅ Comprehensive error handling
- ✅ Rotating log files
- ✅ Data validation at all levels
- ✅ CSV export functionality
- ✅ Modular architecture

## 📁 Project Structure

```
hotel_management/
├── config.py           # Configuration and settings
├── database.py         # Database connection and management
├── auth.py             # Authentication and security
├── models.py           # Business logic and data models
├── utils.py            # GUI utilities and helpers
├── main.py             # Main application (Part 1)
├── main_part2.py       # Additional windows (Part 2)
├── requirements.txt    # Python dependencies
├── .env                # Environment variables (create this)
├── hotel_management.log # Application logs (auto-created)
└── README.md           # This file
```

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- MySQL 5.7 or higher
- pip (Python package manager)

### Step 1: Clone or Download
```bash
# Download all files to a directory
mkdir hotel_management
cd hotel_management
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Setup MySQL Database
```sql
CREATE DATABASE hotel_management_system;
CREATE USER 'hotel_user'@'localhost' IDENTIFIED BY 'your_secure_password';
GRANT ALL PRIVILEGES ON hotel_management_system.* TO 'hotel_user'@'localhost';
FLUSH PRIVILEGES;
```

### Step 4: Create Environment File
Create a `.env` file in the project root:

```env
# Database Configuration
DB_HOST=localhost
DB_USER=hotel_user
DB_PASSWORD=your_secure_password
DB_NAME=hotel_management_system

# Application Settings
APP_TITLE=Grand Hotel Management System

# Optional: Email Configuration
EMAIL_ENABLED=false
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
```

### Step 5: Run the Application
```bash
python main.py
```

## 🔐 Default Login Credentials

```
Username: admin
Password: admin123
```

**⚠️ IMPORTANT: Change the default password immediately after first login!**

## 📖 User Guide

### For Receptionists

#### Adding a Guest
1. Click "👥 Guest Management"
2. Go to "Add Guest" tab
3. Fill in required fields (marked with *)
4. Click "Add Guest"

#### Creating a Booking
1. Click "📅 Create Booking"
2. Search and select a guest
3. Select arrival and departure dates
4. Click "Search Available Rooms"
5. Select a room from the list
6. Add special requests (optional)
7. Click "Create Booking"

#### Check-In
1. Click "🔐 Check-In / Check-Out"
2. Go to "Check-In" tab
3. Select the booking
4. Click "Check-In Selected"

#### Check-Out
1. Ensure payment is completed first
2. Go to "Check-Out" tab
3. Select the booking
4. Click "Check-Out Selected"

#### Processing Payment
1. Click "💳 Payment Management"
2. Select a pending payment
3. Click "Receive Payment"
4. Enter payment method and transaction ID
5. Confirm payment

### For Managers/Admins

#### Room Management
1. Click "🏨 Room Management"
2. Add new rooms or update existing ones
3. Change room status (Available, Maintenance, Cleaning)
4. Mark rooms as cleaned when ready

#### Dashboard Analytics
- View key metrics: occupancy, revenue, arrivals/departures
- Monitor recent bookings
- Track payment status

## 🔧 Configuration

### Application Settings
Edit `config.py` to customize:
- Window sizes
- Color scheme
- Business rules (min/max booking days)
- Room types and statuses
- Payment methods

### Database Settings
All database credentials should be in `.env` file, never in code.

### Logging
- Log files are automatically rotated at 10MB
- 5 backup files are kept
- Logs include INFO, WARNING, and ERROR levels

## 🛡️ Security Best Practices

1. **Change Default Password**: Immediately after installation
2. **Use Strong Passwords**: Min 8 characters with uppercase, lowercase, and digits
3. **Environment Variables**: Never commit `.env` to version control
4. **Regular Backups**: Backup database regularly
5. **Update Dependencies**: Keep Python packages updated
6. **Audit Logs**: Review logs regularly for suspicious activity
7. **Network Security**: Use firewall rules to restrict database access

## 🐛 Troubleshooting

### Database Connection Error
```
Error: Failed to connect to database
```
**Solution**: 
- Check MySQL is running
- Verify credentials in `.env`
- Ensure database exists

### Login Fails
```
Error: Invalid username or password
```
**Solution**:
- Check caps lock
- Verify user exists in database
- Check for account lockout (3 failed attempts)

### Room Already Booked
```
Error: Room is already booked for these dates
```
**Solution**:
- Select different dates
- Choose a different room
- Check existing bookings for conflicts

## 📊 Database Schema

### Tables
- **STAFF**: User accounts and authentication
- **GUEST**: Guest information
- **ROOM**: Room inventory
- **BOOKING**: Reservation records
- **PAYMENT**: Payment transactions
- **AUDIT_LOG**: Activity tracking

### Key Relationships
- BOOKING → GUEST (Many-to-One)
- BOOKING → ROOM (Many-to-One)
- PAYMENT → BOOKING (Many-to-One)
- AUDIT_LOG → STAFF (Many-to-One)

## 🔄 Backup and Restore

### Backup Database
```bash
mysqldump -u hotel_user -p hotel_management_system > backup_$(date +%Y%m%d).sql
```

### Restore Database
```bash
mysql -u hotel_user -p hotel_management_system < backup_20240101.sql
```

## 📈 Future Enhancements

- [ ] Email notifications for bookings
- [ ] SMS reminders
- [ ] Online booking portal
- [ ] Multi-property support
- [ ] Advanced reporting with charts
- [ ] Mobile app
- [ ] Integration with payment gateways
- [ ] Housekeeping module
- [ ] Inventory management
- [ ] Staff scheduling

## 🤝 Contributing

To contribute to this project:
1. Test thoroughly before submitting changes
2. Follow existing code style
3. Add logging for new features
4. Update documentation
5. Ensure security best practices

## 📝 License

This project is provided as-is for educational and commercial use.

## 👨‍💻 Support

For issues or questions:
- Check the troubleshooting section
- Review log files for error details
- Ensure all dependencies are installed

## 🔒 Security Notice

This system handles sensitive guest and payment information. Ensure:
- Secure network environment
- Regular security audits
- Compliance with data protection regulations (GDPR, PCI-DSS)
- Encrypted connections in production

## Version History

### v2.0.0 (Current)
- Complete rewrite with modular architecture
- Enhanced security (bcrypt, audit logs)
- Connection pooling
- Comprehensive error handling
- Transaction management
- Race condition prevention
- Improved GUI with better UX
- CSV export functionality
- Advanced validation

### v1.0.0 (Original)
- Basic hotel management features
- Simple authentication
- MySQL integration
