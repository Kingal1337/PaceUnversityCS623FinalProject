# Pace CS623 PostgreSQL Final Project

This project implements a small PostgreSQL database application in Python to demonstrate ACID compliant transactions work in practice. It includes schema creation, sample data loading, and several database operations that demonstrate atomicity, consistency, isolation, and durability.
</p>

## Getting Started
Follow the steps below to set up and run the project on run machine

### Prerequistes
- Python 3
- pip 24.3.1
- PostgreSQL 18.1
- Required Python Packages:
    - `psycopg2`
    - `tabulate`

### PostgreSQL Setup
1) Install PostgreSQL
2) Make sure the PostgreSQL service is running
3) Create a database (default is `postgres`)
4) Update your connection settings at the top of `main.py`
5) Ensure your user has permission to create tables and insert data

### How to run
1) Download/Clone this repository
2) Go to root directory of repository
3) Run `pip install -r requirements.txt`
4) Run `py main.py`

## Authors

- Alan Tsui - [GitHub](https://www.github.com/Kingal1337)
- Saba Alam - [GitHub](https://www.github.com/sabaalam9730)
