"""
Scarlet Roasters · the operations database as Django models — a map of the tables you built.

The database came first. Weeks 1–4 designed it (ER model → relational schema → schema_v1.sql)
and built it on Neon by hand, in SQL. These classes do not create those tables; they DESCRIBE
them to Django, one class per table, so that Python code can ask the database questions
without writing the SQL by hand — and so that the admin can give the company a back office.

    class Meta:
        db_table = "coffees"     # which table this class stands for
        managed = False          # the table exists; Django never creates, alters or drops it

The rule for every line: the model must agree with the table that exists. Check it with

    python manage.py checkmodels      # reads the live database and compares, column by column
    python manage.py counts           # the eleven row counts, through the models

Conventions (the cheat sheet has the full table):
  * Field names are the column names. A ForeignKey named `customer` becomes the column
    customer_id — exactly what the schema has. Where the schema's foreign-key column does
    not end in _id (products.coffee, order_lines.sku, inventory.sku, order_no), db_column= says so.
  * on_delete=PROTECT: the schema's REFERENCES has no ON DELETE clause, so PostgreSQL refuses
    to delete a parent that still has children. PROTECT makes Django refuse first, with a
    readable error, instead of letting the database raise one.
  * NOT NULL is Django's default — the opposite of SQL. A nullable column needs null=True
    (database) and blank=True (forms).
  * The CHECK and UNIQUE constraints are IN THE DATABASE already (schema_v1.sql). Repeating
    them in Meta.constraints lets Django check them in a form before the database has to —
    the admin shows "Constraint … is violated" instead of a 500. `choices` is for the dropdown.

Week 6 lab: Coffee and Product are written below. Part 2: the other nine (checklist at the end).
"""

from django.db import models
from django.db.models import Q


# ---------------------------------------------------------------- master data

class Coffee(models.Model):
    # CREATE TABLE coffees (
    coffee = models.CharField(max_length=40, primary_key=True)   #   coffee  VARCHAR(40) PRIMARY KEY  — a natural key
    origin = models.CharField(max_length=40)                     #   origin  VARCHAR(40) NOT NULL     — NOT NULL is the default
    roast_level = models.CharField(max_length=20)                #   roast_level VARCHAR(20) NOT NULL
    supplier = models.CharField(max_length=40)                   #   supplier VARCHAR(40) NOT NULL
    green_lbs_on_hand = models.IntegerField()                    #   green_lbs_on_hand INTEGER NOT NULL CHECK (>= 0)  — the CHECK is in Meta
    last_green_delivery = models.DateField(null=True, blank=True)  # last_green_delivery DATE          — nullable: null=True, blank=True

    class Meta:
        db_table = "coffees"                                     # the table this class stands for
        managed = False                                          # it exists; Django never creates or drops it
        constraints = [
            models.CheckConstraint(condition=Q(green_lbs_on_hand__gte=0), name="coffees_green_lbs_on_hand_check"),
        ]

    def __str__(self):                                           # what the admin (and {{ p.coffee }}) prints
        return self.coffee


class Product(models.Model):
    # CREATE TABLE products (
    sku = models.CharField(max_length=10, primary_key=True)      #   sku VARCHAR(10) PRIMARY KEY  — the SKU on the price list
    product_name = models.CharField(max_length=60)               #   product_name VARCHAR(60) NOT NULL
    coffee = models.ForeignKey(                                  #   coffee VARCHAR(40) REFERENCES coffees (coffee)
        Coffee, on_delete=models.PROTECT,                        #     no ON DELETE clause in the schema → PROTECT
        null=True, blank=True,                                   #     NULL for the tote bag
        db_column="coffee",                                      #     the column is "coffee", not "coffee_id"
        related_name="products",                                 #     coffee.products.all() — the reverse direction
    )
    size = models.CharField(max_length=20, null=True, blank=True)  # size VARCHAR(20)
    retail_price = models.DecimalField(max_digits=8, decimal_places=2)      # NUMERIC(8,2) NOT NULL CHECK (> 0)
    wholesale_price = models.DecimalField(max_digits=8, decimal_places=2)   # NUMERIC(8,2) NOT NULL CHECK (> 0)
    active = models.BooleanField(default=True)                   #   active BOOLEAN NOT NULL DEFAULT TRUE

    class Meta:
        db_table = "products"
        managed = False
        constraints = [
            models.CheckConstraint(condition=Q(retail_price__gt=0), name="products_retail_price_check"),
            models.CheckConstraint(condition=Q(wholesale_price__gt=0), name="products_wholesale_price_check"),
        ]

    def __str__(self):
        return self.product_name


# ---------------------------------------------------------------- Part 2: the other nine tables
#
# Write them in this order (parents before children), each one from its CREATE TABLE in schema_v1.sql,
# every one with  db_table = "..."  and  managed = False  in Meta. After each one or two:
# python manage.py checkmodels — it reads your Neon tables and tells you exactly what disagrees.
#
#   Customer     customers      customer_id = models.IntegerField(primary_key=True)  — the spreadsheet's ids, not generated
#                               customer_type: choices=[("Wholesale","Wholesale"),("Retail","Retail")] for the admin,
#                               AND a CheckConstraint(Q(customer_type__in=[...])) to mirror the database's CHECK.
#                               credit_limit: DecimalField(max_digits=10, decimal_places=2, null=True, blank=True);
#                               its CHECK: Q(credit_limit__gte=0) | Q(credit_limit__isnull=True)  (NULL is not a violation).
#   Address      addresses      address_id = models.AutoField(primary_key=True)  — GENERATED AS IDENTITY
#                               customer = ForeignKey(Customer, on_delete=PROTECT, related_name="addresses")  → column customer_id
#                               state: CharField(max_length=2).  is_current: BooleanField(default=True)
#                               UNIQUE (customer_id, street, city, state, zip) → UniqueConstraint(fields=[...], name="addresses_customer_id_street_city_state_zip_key")
#                               the partial unique index addresses_one_current →
#                                   UniqueConstraint(fields=["customer"], condition=Q(is_current=True), name="addresses_one_current")
#                               class Meta also wants verbose_name_plural = "addresses" (Django would say "Addresss").
#   Employee     employees      employee_id = AutoField(primary_key=True); role with choices + CheckConstraint (four roles)
#   Inventory    inventory      the primary key IS the foreign key:
#                                   product = models.OneToOneField(Product, on_delete=PROTECT, primary_key=True,
#                                                                  db_column="sku", related_name="inventory")
#                               on_hand_bags, reorder_point: IntegerField + CheckConstraint(>= 0) each (rule 1)
#   SalesOrder   sales_orders   order_no = CharField(max_length=10, primary_key=True)
#                               customer → ForeignKey(Customer)  (column customer_id)
#                               status: choices (six states) + CheckConstraint
#                               taken_by = ForeignKey(Employee, null=True, blank=True, related_name="orders_taken")  → taken_by_id; NULL = web order
#                               ship_to_address = ForeignKey(Address, related_name="orders_shipped_here")             → ship_to_address_id
#   OrderLine    order_lines    FIRST run v1_1_order_lines.sql in the Neon SQL Editor (once). schema v1.0 keyed this table
#                               (order_no, line_no); Django's admin and forms need a single-column key, so v1.1 adds a
#                               generated line_id and keeps (order_no, line_no) UNIQUE. Then:
#                               line_id = AutoField(primary_key=True)
#                               order = ForeignKey(SalesOrder, on_delete=PROTECT, db_column="order_no", related_name="lines")
#                               product = ForeignKey(Product, on_delete=PROTECT, db_column="sku", related_name="order_lines")
#                               qty: IntegerField + CheckConstraint(qty__gt=0).  unit_price: DecimalField(8, 2).
#                               UniqueConstraint(fields=["order", "line_no"], name="order_lines_order_no_line_no_key")
#   Shipment     shipments      shipment_id = AutoField(primary_key=True)
#                               order = OneToOneField(SalesOrder, on_delete=PROTECT, db_column="order_no", related_name="shipment")  — UNIQUE: one box per order
#                               carrier: choices Van/UPS + CheckConstraint
#   Invoice      invoices       invoice_no = CharField(max_length=10, primary_key=True)
#                               order = OneToOneField(SalesOrder, ..., db_column="order_no", related_name="invoice")  — one invoice per order
#   Payment      payments       payment_id = AutoField(primary_key=True)
#                               order = ForeignKey(SalesOrder, ..., db_column="order_no", related_name="payments")  — many payments per order
#
# Then: makemigrations operations (a 0002 that creates no tables — it records the map) → migrate →
#       python manage.py checkmodels → eleven "ok" → python manage.py counts → eleven "ok".



class Customer(models.Model):
    WHOLESALE = "Wholesale"
    RETAIL = "Retail"

    customer_id = models.IntegerField(primary_key=True)
    customer_name = models.CharField(max_length=80)
    customer_type = models.CharField(
        max_length=10,
        choices=[
            ("Wholesale", "Wholesale"),
            ("Retail", "Retail"),
        ],
    )
    contact_name = models.CharField(max_length=80, null=True, blank=True)
    email = models.CharField(max_length=120, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    credit_limit = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    payment_terms = models.CharField(max_length=10, null=True, blank=True)
    resale_cert = models.CharField(max_length=20, null=True, blank=True)
    customer_since = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "customers"
        managed = False
        constraints = [
            models.CheckConstraint(
                condition=Q(customer_type__in=["Wholesale", "Retail"]),
                name="customers_customer_type_check",
            ),
            models.CheckConstraint(
                condition=Q(credit_limit__gte=0) | Q(credit_limit__isnull=True),
                name="customers_credit_limit_check",
            ),
        ]

    def __str__(self):
        return self.customer_name



class Address(models.Model):
    address_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="addresses",
    )
    street = models.CharField(max_length=80)
    city = models.CharField(max_length=40)
    state = models.CharField(max_length=2)
    zip = models.CharField(max_length=10)
    is_current = models.BooleanField(default=True)

    class Meta:
        db_table = "addresses"
        managed = False
        verbose_name_plural = "addresses"
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "street", "city", "state", "zip"],
                name="addresses_customer_id_street_city_state_zip_key",
            ),
            models.UniqueConstraint(
                fields=["customer"],
                condition=Q(is_current=True),
                name="addresses_one_current",
            ),
        ]

    def __str__(self):
        return f"{self.street}, {self.city}, {self.state}"



class Employee(models.Model):
    employee_id = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    role = models.CharField(
        max_length=20,
        choices=[
            ("Owner", "Owner"),
            ("Sales", "Sales"),
            ("Warehouse", "Warehouse"),
            ("Bookkeeping", "Bookkeeping"),
        ],
    )

    class Meta:
        db_table = "employees"
        managed = False
        constraints = [
            models.CheckConstraint(
                condition=Q(role__in=[
                    "Owner", "Sales", "Warehouse", "Bookkeeping"
                ]),
                name="employees_role_check",
            ),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"



class Inventory(models.Model):
    product = models.OneToOneField(
        Product,
        on_delete=models.PROTECT,
        primary_key=True,
        db_column="sku",
        related_name="inventory",
    )
    on_hand_bags = models.IntegerField()
    reorder_point = models.IntegerField()
    last_roast_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "inventory"
        managed = False
        verbose_name_plural = "inventories"
        constraints = [
            models.CheckConstraint(
                condition=Q(on_hand_bags__gte=0),
                name="inventory_on_hand_bags_check",
            ),
            models.CheckConstraint(
                condition=Q(reorder_point__gte=0),
                name="inventory_reorder_point_check",
            ),
        ]

    def __str__(self):
        return str(self.product_id)



class SalesOrder(models.Model):
    order_no = models.CharField(max_length=10, primary_key=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="orders",
    )
    order_date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=[
            ("Draft", "Draft"),
            ("Confirmed", "Confirmed"),
            ("Shipped", "Shipped"),
            ("Invoiced", "Invoiced"),
            ("Paid", "Paid"),
            ("Cancelled", "Cancelled"),
        ],
    )
    taken_by = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="orders_taken",
    )
    ship_to_address = models.ForeignKey(
        Address,
        on_delete=models.PROTECT,
        related_name="orders_shipped_here",
    )

    class Meta:
        db_table = "sales_orders"
        managed = False
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=[
                    "Draft", "Confirmed", "Shipped",
                    "Invoiced", "Paid", "Cancelled",
                ]),
                name="sales_orders_status_check",
            ),
        ]

    def __str__(self):
        return self.order_no




class OrderLine(models.Model):
    line_id = models.AutoField(primary_key=True)

    order = models.ForeignKey(
        SalesOrder,
        on_delete=models.PROTECT,
        db_column="order_no",
        related_name="lines",
    )
    line_no = models.IntegerField()

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        db_column="sku",
        related_name="order_lines",
    )
    grind = models.CharField(
        max_length=15,
        null=True,
        blank=True,
    )
    qty = models.IntegerField()
    unit_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
    )

    class Meta:
        db_table = "order_lines"
        managed = False
        constraints = [
            models.CheckConstraint(
                condition=Q(qty__gt=0),
                name="order_lines_qty_check",
            ),
        ]

    def __str__(self):
        return f"{self.order_id} - Line {self.line_no}"
    
    @property
    def line_total(self):
        return self.qty * self.unit_price




class Shipment(models.Model):
    shipment_id = models.AutoField(primary_key=True)

    order = models.OneToOneField(
        SalesOrder,
        on_delete=models.PROTECT,
        db_column="order_no",
        related_name="shipment",
    )

    ship_date = models.DateField()

    carrier = models.CharField(
        max_length=10,
        choices=[
            ("Van", "Van"),
            ("UPS", "UPS"),
        ],
    )

    tracking = models.CharField(
        max_length=30,
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "shipments"
        managed = False
        constraints = [
            models.CheckConstraint(
                condition=Q(carrier__in=["Van", "UPS"]),
                name="shipments_carrier_check",
            ),
        ]

    def __str__(self):
        return f"Shipment {self.shipment_id}"



class Invoice(models.Model):
    invoice_no = models.CharField(
        max_length=10,
        primary_key=True,
    )

    order = models.OneToOneField(
        SalesOrder,
        on_delete=models.PROTECT,
        db_column="order_no",
        related_name="invoice",
    )

    invoice_date = models.DateField()

    class Meta:
        db_table = "invoices"
        managed = False

    def __str__(self):
        return self.invoice_no



class Payment(models.Model):
    payment_id = models.AutoField(primary_key=True)

    order = models.ForeignKey(
        SalesOrder,
        on_delete=models.PROTECT,
        db_column="order_no",
        related_name="payments",
    )

    paid_date = models.DateField()

    class Meta:
        db_table = "payments"
        managed = False

    def __str__(self):
        return f"Payment {self.payment_id}"
