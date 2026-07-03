import os
from datetime import datetime

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, g
)
from flask_bcrypt import Bcrypt
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Text,
    DateTime, ForeignKey, Boolean
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker, scoped_session

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_URL = "sqlite:///" + os.path.join(BASE_DIR, "cloudstitch.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key"
bcrypt = Bcrypt(app)

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = scoped_session(sessionmaker(bind=engine, autoflush=False))
Base = declarative_base()

# ---------- Models ----------

class Branch(Base):
    __tablename__ = "Branch"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    city = Column(String, nullable=False)
    address = Column(Text, nullable=False)
    phone = Column(String)

    employees = relationship("Employee", back_populates="branch")
    orders = relationship("Order", back_populates="branch")
    appointments = relationship("Appointment", back_populates="branch")


class Customer(Base):
    __tablename__ = "Customer"
    id = Column(Integer, primary_key=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone = Column(String)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    default_branch_id = Column(Integer, ForeignKey("Branch.id"))

    measurements = relationship("CustomerMeasurement", uselist=False, back_populates="customer")
    orders = relationship("Order", back_populates="customer")
    reviews = relationship("Review", back_populates="customer")


class CustomerMeasurement(Base):
    __tablename__ = "CustomerMeasurement"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("Customer.id"), unique=True, nullable=False)
    height_cm = Column(Float)
    chest = Column(Float)
    waist = Column(Float)
    hips = Column(Float)
    sleeve_length = Column(Float)
    notes = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="measurements")


class Employee(Base):
    __tablename__ = "Employee"
    id = Column(Integer, primary_key=True)
    full_name = Column(String, nullable=False)
    phone = Column(String)
    role = Column(String, default="staff", nullable=False)
    branch_id = Column(Integer, ForeignKey("Branch.id"))

    branch = relationship("Branch", back_populates="employees")
    auth = relationship("StaffAuth", uselist=False, back_populates="employee")


class StaffAuth(Base):
    __tablename__ = "StaffAuth"
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey("Employee.id"), unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="auth")


class MenuItem(Base):
    __tablename__ = "MenuItem"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    description = Column(Text)
    base_price = Column(Float, nullable=False)
    estimated_days = Column(Integer, default=7)
    is_active = Column(Boolean, default=True)

    order_items = relationship("OrderItem", back_populates="menu_item")


class DeliveryPartner(Base):
    __tablename__ = "DeliveryPartner"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    phone = Column(String)
    service_area = Column(String)
    rating = Column(Float)

    orders = relationship("Order", back_populates="delivery_partner")


class Distributor(Base):
    __tablename__ = "Distributor"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    contact_person = Column(String)
    phone = Column(String)
    city = Column(String)
    supply_type = Column(String)


class Order(Base):
    __tablename__ = "Order"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("Customer.id"), nullable=False)
    branch_id = Column(Integer, ForeignKey("Branch.id"))
    status = Column(String, default="Pending", nullable=False)
    total_amount = Column(Float, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    delivery_address = Column(Text)
    delivery_partner_id = Column(Integer, ForeignKey("DeliveryPartner.id"))
    notes = Column(Text)

    customer = relationship("Customer", back_populates="orders")
    branch = relationship("Branch", back_populates="orders")
    delivery_partner = relationship("DeliveryPartner", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "OrderItem"
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("Order.id"), nullable=False)
    menu_item_id = Column(Integer, ForeignKey("MenuItem.id"), nullable=False)
    quantity = Column(Integer, default=1, nullable=False)
    unit_price = Column(Float, nullable=False)
    subtotal = Column(Float, nullable=False)
    custom_notes = Column(Text)

    order = relationship("Order", back_populates="items")
    menu_item = relationship("MenuItem", back_populates="order_items")


class Review(Base):
    __tablename__ = "Review"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("Customer.id"))
    rating = Column(Integer, nullable=False)
    comment = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="reviews")


class Appointment(Base):
    __tablename__ = "Appointment"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("Customer.id"), nullable=False)
    branch_id = Column(Integer, ForeignKey("Branch.id"))
    appointment_date = Column(DateTime, nullable=False)
    status = Column(String, default="Scheduled", nullable=False)
    notes = Column(Text)

    customer = relationship("Customer")
    branch = relationship("Branch", back_populates="appointments")


Base.metadata.create_all(bind=engine)

# ---------- Helpers ----------

@app.before_request
def load_db():
    g.db = SessionLocal()
    g.customer = None
    g.staff = None
    if "customer_id" in session:
        g.customer = g.db.query(Customer).get(session["customer_id"])
    if "staff_id" in session:
        g.staff = g.db.query(StaffAuth).get(session["staff_id"])


@app.teardown_appcontext
def shutdown_session(exception=None):
    SessionLocal.remove()


def login_required(view):
    def wrapped(*args, **kwargs):
        if not g.customer:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    wrapped.__name__ = view.__name__
    return wrapped


def staff_required(view):
    def wrapped(*args, **kwargs):
        if not g.staff:
            flash("Staff login required.", "warning")
            return redirect(url_for("staff_login"))
        return view(*args, **kwargs)
    wrapped.__name__ = view.__name__
    return wrapped

# ---------- Public / Customer routes ----------

@app.route("/")
def home():
    reviews = g.db.query(Review).order_by(Review.created_at.desc()).limit(5).all()
    services = g.db.query(MenuItem).filter_by(is_active=True).limit(4).all()
    return render_template("home.html", reviews=reviews, services=services)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").lower().strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        if not full_name or not email or not password:
            flash("Name, email and password are required.", "danger")
            return redirect(url_for("register"))
        if password != confirm:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("register"))

        existing = g.db.query(Customer).filter_by(email=email).first()
        if existing:
            flash("Email already registered. Please login.", "warning")
            return redirect(url_for("login"))

        pw_hash = bcrypt.generate_password_hash(password).decode("utf-8")
        customer = Customer(full_name=full_name, email=email, phone=phone, password_hash=pw_hash)
        g.db.add(customer)
        g.db.commit()
        flash("Registration successful. Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").lower().strip()
        password = request.form.get("password", "")
        customer = g.db.query(Customer).filter_by(email=email).first()
        if not customer or not bcrypt.check_password_hash(customer.password_hash, password):
            flash("Invalid credentials.", "danger")
            return redirect(url_for("login"))
        session.clear()
        session["customer_id"] = customer.id
        flash("Welcome back to CloudStitch!", "success")
        return redirect(url_for("home"))
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("home"))


@app.route("/shop")
def shop():
    items = g.db.query(MenuItem).filter_by(is_active=True).all()
    branches = g.db.query(Branch).all()
    return render_template("shop.html", items=items, branches=branches)


@app.route("/order", methods=["POST"])
@login_required
def order():
    item_ids = request.form.getlist("item_id")
    quantities = request.form.getlist("quantity")
    address = request.form.get("delivery_address", "").strip()
    notes = request.form.get("notes", "").strip()
    branch_id = request.form.get("branch_id")

    if not item_ids:
        flash("Cart is empty.", "warning")
        return redirect(url_for("shop"))

    order = Order(
        customer_id=g.customer.id,
        branch_id=int(branch_id) if branch_id else None,
        delivery_address=address,
        notes=notes,
        status="Pending",
    )

    total = 0
    for i, q in zip(item_ids, quantities):
        try:
            menu_item = g.db.query(MenuItem).get(int(i))
        except (ValueError, TypeError):
            menu_item = None
        if not menu_item:
            continue
        try:
            qty = max(int(q), 1)
        except (ValueError, TypeError):
            qty = 1

        subtotal = menu_item.base_price * qty
        order_item = OrderItem(
            menu_item=menu_item,
            quantity=qty,
            unit_price=menu_item.base_price,
            subtotal=subtotal,
        )
        order.items.append(order_item)
        total += subtotal

    if total <= 0:
        flash("No valid items selected.", "warning")
        return redirect(url_for("shop"))

    order.total_amount = total
    g.db.add(order)
    g.db.commit()

    flash("Order placed successfully.", "success")
    return redirect(url_for("bill", order_id=order.id))


@app.route("/my-orders")
@login_required
def my_orders():
    orders = (
        g.db.query(Order)
        .filter_by(customer_id=g.customer.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("my_orders.html", orders=orders)


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    measurements = g.customer.measurements
    branches = g.db.query(Branch).all()
    if request.method == "POST":
        g.customer.full_name = request.form.get("full_name", g.customer.full_name)
        g.customer.phone = request.form.get("phone", g.customer.phone)
        branch_id = request.form.get("default_branch_id")
        if branch_id:
            g.customer.default_branch_id = int(branch_id)

        if not measurements:
            measurements = CustomerMeasurement(customer=g.customer)
            g.db.add(measurements)
        measurements.height_cm = request.form.get("height_cm") or None
        measurements.chest = request.form.get("chest") or None
        measurements.waist = request.form.get("waist") or None
        measurements.hips = request.form.get("hips") or None
        measurements.sleeve_length = request.form.get("sleeve_length") or None
        measurements.notes = request.form.get("measurement_notes", "")
        measurements.updated_at = datetime.utcnow()

        g.db.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("profile"))

    return render_template(
        "profile.html",
        customer=g.customer,
        measurements=measurements,
        branches=branches,
    )


@app.route("/review", methods=["GET", "POST"])
@login_required
def review():
    if request.method == "POST":
        rating = int(request.form.get("rating", 5))
        comment = request.form.get("comment", "").strip()
        if rating < 1 or rating > 5:
            flash("Rating must be between 1 and 5.", "danger")
            return redirect(url_for("review"))
        rev = Review(customer_id=g.customer.id, rating=rating, comment=comment)
        g.db.add(rev)
        g.db.commit()
        flash("Thank you for your feedback!", "success")
        return redirect(url_for("home"))
    return render_template("review.html")


@app.route("/bill/<int:order_id>")
@login_required
def bill(order_id):
    order = (
        g.db.query(Order)
        .filter_by(id=order_id, customer_id=g.customer.id)
        .first()
    )
    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for("my_orders"))
    return render_template("bill.html", order=order)


# ---------- Staff routes ----------

@app.route("/staff/register", methods=["GET", "POST"])
def staff_register():
    db = g.db
    branches = db.query(Branch).all()
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").lower().strip()
        phone = request.form.get("phone", "").strip()
        branch_id = request.form.get("branch_id")
        role = request.form.get("role", "staff")
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        if not full_name or not email or not password:
            flash("Name, email and password are required.", "danger")
            return redirect(url_for("staff_register"))
        if password != confirm:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("staff_register"))

        existing = db.query(StaffAuth).filter_by(email=email).first()
        if existing:
            flash("Staff email already exists.", "warning")
            return redirect(url_for("staff_login"))

        emp = Employee(
            full_name=full_name,
            phone=phone,
            role=role,
            branch_id=int(branch_id) if branch_id else None,
        )
        db.add(emp)
        db.flush()
        pw_hash = bcrypt.generate_password_hash(password).decode("utf-8")
        auth = StaffAuth(employee_id=emp.id, email=email, password_hash=pw_hash)
        db.add(auth)
        db.commit()
        flash("Staff registered. You can login now.", "success")
        return redirect(url_for("staff_login"))

    return render_template("staff_register.html", branches=branches)


@app.route("/staff/login", methods=["GET", "POST"])
def staff_login():
    if request.method == "POST":
        email = request.form.get("email", "").lower().strip()
        password = request.form.get("password", "")
        staff = g.db.query(StaffAuth).filter_by(email=email).first()
        if not staff or not bcrypt.check_password_hash(staff.password_hash, password):
            flash("Invalid staff credentials.", "danger")
            return redirect(url_for("staff_login"))
        session.clear()
        session["staff_id"] = staff.id
        flash("Welcome, CloudStitch team member.", "success")
        return redirect(url_for("staff_dashboard"))
    return render_template("staff_login.html")


@app.route("/staff/dashboard")
@staff_required
def staff_dashboard():
    db = g.db
    orders = (
        db.query(Order)
        .order_by(Order.created_at.desc())
        .limit(20)
        .all()
    )
    reviews = db.query(Review).order_by(Review.created_at.desc()).limit(10).all()
    distributors = db.query(Distributor).all()
    partners = db.query(DeliveryPartner).all()
    appointments = db.query(Appointment).order_by(Appointment.appointment_date.desc()).limit(10).all()
    return render_template(
        "staff_dashboard.html",
        orders=orders,
        reviews=reviews,
        distributors=distributors,
        partners=partners,
        appointments=appointments,
    )


@app.route("/staff/order/<int:order_id>/status", methods=["POST"])
@staff_required
def update_order_status(order_id):
    new_status = request.form.get("status", "Pending")
    order = g.db.query(Order).get(order_id)
    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for("staff_dashboard"))
    order.status = new_status
    g.db.commit()
    flash("Order status updated.", "success")
    return redirect(url_for("staff_dashboard"))


@app.route("/staff/logout")
def staff_logout():
    session.pop("staff_id", None)
    flash("Staff logged out.", "info")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
