PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS OrderItem;
DROP TABLE IF EXISTS "Order";
DROP TABLE IF EXISTS Review;
DROP TABLE IF EXISTS Appointment;
DROP TABLE IF EXISTS CustomerMeasurement;
DROP TABLE IF EXISTS Customer;
DROP TABLE IF EXISTS StaffAuth;
DROP TABLE IF EXISTS Employee;
DROP TABLE IF EXISTS MenuItem;
DROP TABLE IF EXISTS Distributor;
DROP TABLE IF EXISTS DeliveryPartner;
DROP TABLE IF EXISTS Branch;

CREATE TABLE Branch (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    address TEXT NOT NULL,
    phone TEXT
);

CREATE TABLE Customer (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT,
    password_hash TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    default_branch_id INTEGER,
    FOREIGN KEY (default_branch_id) REFERENCES Branch(id)
);

CREATE TABLE CustomerMeasurement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL UNIQUE,
    height_cm REAL,
    chest REAL,
    waist REAL,
    hips REAL,
    sleeve_length REAL,
    notes TEXT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES Customer(id) ON DELETE CASCADE
);

CREATE TABLE Employee (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    phone TEXT,
    role TEXT NOT NULL DEFAULT 'staff',
    branch_id INTEGER,
    FOREIGN KEY (branch_id) REFERENCES Branch(id)
);

CREATE TABLE StaffAuth (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES Employee(id) ON DELETE CASCADE
);

CREATE TABLE MenuItem (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT,
    base_price REAL NOT NULL,
    estimated_days INTEGER DEFAULT 7,
    is_active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE "Order" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    branch_id INTEGER,
    status TEXT NOT NULL DEFAULT 'Pending',
    total_amount REAL NOT NULL DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    delivery_address TEXT,
    delivery_partner_id INTEGER,
    notes TEXT,
    FOREIGN KEY (customer_id) REFERENCES Customer(id),
    FOREIGN KEY (branch_id) REFERENCES Branch(id),
    FOREIGN KEY (delivery_partner_id) REFERENCES DeliveryPartner(id)
);

CREATE TABLE OrderItem (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    menu_item_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    unit_price REAL NOT NULL,
    subtotal REAL NOT NULL,
    custom_notes TEXT,
    FOREIGN KEY (order_id) REFERENCES "Order"(id) ON DELETE CASCADE,
    FOREIGN KEY (menu_item_id) REFERENCES MenuItem(id)
);

CREATE TABLE Review (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES Customer(id)
);

CREATE TABLE Distributor (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    contact_person TEXT,
    phone TEXT,
    city TEXT,
    supply_type TEXT
);

CREATE TABLE DeliveryPartner (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    service_area TEXT,
    rating REAL
);

CREATE TABLE Appointment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    branch_id INTEGER,
    appointment_date DATETIME NOT NULL,
    status TEXT NOT NULL DEFAULT 'Scheduled',
    notes TEXT,
    FOREIGN KEY (customer_id) REFERENCES Customer(id),
    FOREIGN KEY (branch_id) REFERENCES Branch(id)
);

/* Sample data */

INSERT INTO Branch (name, city, address, phone) VALUES
('CloudStitch Main Studio', 'Pune', 'MG Road, Camp', '+91-9876543210'),
('CloudStitch Express', 'Mumbai', 'Bandra West, Linking Road', '+91-9988776655');

INSERT INTO MenuItem (name, category, description, base_price, estimated_days) VALUES
('Women Blouse Stitching', 'Women', 'Custom-stitched blouse with your fabric', 799, 5),
('Kurta Alteration', 'Unisex', 'Length and fit alteration for kurta', 399, 3),
('Men Formal Shirt Stitching', 'Men', 'Made-to-measure formal shirt', 1299, 7),
('Lehenga Stitching', 'Women', 'Heavy bridal lehenga stitching', 4999, 14);

INSERT INTO Distributor (name, contact_person, phone, city, supply_type) VALUES
('Fabric World', 'Rohit Shah', '+91-9000000001', 'Pune', 'Fabrics'),
('ButtonHub', 'Ayesha Khan', '+91-9000000002', 'Mumbai', 'Buttons & Accessories');

INSERT INTO DeliveryPartner (name, phone, service_area, rating) VALUES
('SwiftCourier', '+91-7000000001', 'Pune, Mumbai', 4.6),
('CityRiders', '+91-7000000002', 'Pune', 4.3);
