
# Scarlet Roasters | Relational Database & Web Application

## Project Overview

Scarlet Roasters is a database-driven web application designed for a fictional coffee roasting and distribution business. The project was developed as part of the Relational Database course at Rutgers Business School.

The application integrates a relational database with a Django web interface to support business operations, including customer management, product inventory, sales orders, shipments, invoicing, and payments.

## Live Demo

[View the Scarlet Roasters Website](https://scarlet-app-mr1867.vercel.app)

## Key Features

- Dynamic coffee product catalog connected to a PostgreSQL database
- Customer and address management
- Product and inventory management
- Sales order processing and order line tracking
- Shipment, invoice, and payment tracking
- Employee records and role-based workflows
- Business rule validation and data integrity
- Cloud database integration and web application deployment

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python, SQL |
| Web Framework | Django |
| Database | PostgreSQL |
| Frontend | HTML, CSS, Bootstrap |
| Cloud Database | Neon |
| Deployment | Vercel |
| Version Control | Git, GitHub |
| Development Environment | Visual Studio Code |

## Database Design

The relational database was designed to support interconnected business operations while maintaining data consistency and integrity.

Key database concepts applied throughout the project include:

- Entity-relationship modeling (ERD)
- Relational database design and normalization
- Primary and foreign key relationships
- SQL queries, joins, and aggregations
- Referential integrity
- Business rule implementation and validation

## Database Scale

The completed project included the following records:

| Database Entity | Record Count |
|---|---:|
| Customers | 92 |
| Addresses | 93 |
| Employees | 5 |
| Coffees | 8 |
| Products | 25 |
| Inventory | 25 |
| Sales Orders | 987 |
| Order Lines | 2,660 |
| Shipments | 941 |
| Invoices | 729 |
| Payments | 896 |
| **Total** | **6,461** |

## Project Results

- Successfully validated all 12 required business rules.
- Implemented a relational database containing over 6,400 records across 11 business entities.
- Integrated a PostgreSQL cloud database with a Django web application.
- Successfully deployed the application using Vercel.
- Applied database management concepts to a simulated real-world business environment.

## Local Development

### Prerequisites

- Python 3.12
- PostgreSQL database
- Git

### Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the required database connection and environment variables before starting the application.

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Author

**Maira Rasheed**

Rutgers Business School  
Business Analytics and Information Technology  
Class of 2027
