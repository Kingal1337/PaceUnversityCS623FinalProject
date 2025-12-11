import psycopg2
from tabulate import tabulate

DB_NAME = "postgres"
DB_USER = "postgres"
DB_PASSWORD = "mysecretpassword"
DB_HOST = "localhost"
DB_PORT = "5432"


def get_connection():
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
    )
    return conn


def initalize_database(conn):
    create_tables(conn)
    fill_data(conn)


# Drops and recreates Product, Depot, and Stock Tables
def create_tables(conn):
    with conn.cursor() as cur:
        print("Dropping existing tables (if any)...")
        cur.execute(
            """
            DROP TABLE IF EXISTS Stock;
            DROP TABLE IF EXISTS Product;
            DROP TABLE IF EXISTS Depot;
        """
        )

        print("Creating tables Product, Depot, Stock...")
        cur.execute(
            """
            CREATE TABLE Product (
                prodid VARCHAR(10) PRIMARY KEY,
                pname  VARCHAR(50) NOT NULL,
                price  FLOAT NOT NULL
                
    
            );
        """
        )

        cur.execute(
            """
            CREATE TABLE Depot (
                depid  VARCHAR(10) PRIMARY KEY,
                addr   VARCHAR(50) NOT NULL,
                volume INT NOT NULL
            );
        """
        )

        cur.execute(
            """
            CREATE TABLE Stock (
                prodid   VARCHAR(10),
                depid    VARCHAR(10),
                quantity INT NOT NULL,
                PRIMARY KEY (prodid, depid),
                CONSTRAINT fk_stock_product
                    FOREIGN KEY (prodid)
                    REFERENCES Product (prodid)
                    ON DELETE CASCADE
                    ON UPDATE CASCADE,
                CONSTRAINT fk_stock_depot
                    FOREIGN KEY (depid)
                    REFERENCES Depot (depid)
                    ON DELETE CASCADE
                    ON UPDATE CASCADE
            );
        """
        )

        # Consistency
        # Because we set reactive rules on the tables this ensures that consistency is maintained
        # For example if I were to delete a product, the associated Stock rows are automatically deleted

        print("Tables created.\n")


# Fills the table with sample data
def fill_data(conn):
    with conn.cursor() as cur:
        print("Inserting sample data into Product...")
        cur.execute(
            """
            INSERT INTO Product (prodid, pname, price) VALUES
            ('p1', 'tape', 2.5),
            ('p2', 'tv', 250),
            ('p3', 'vcr', 80);
        """
        )

        print("Inserting sample data into Depot...")
        cur.execute(
            """
            INSERT INTO Depot (depid, addr, volume) VALUES
            ('d1', 'New York', 9000),
            ('d2', 'Syracuse', 6000),
            ('d4', 'New York', 2000);
        """
        )

        print("Inserting sample data into Stock...")
        cur.execute(
            """
            INSERT INTO Stock (prodid, depid, quantity) VALUES
            ('p1', 'd1', 1000),
            ('p1', 'd2', -100),
            ('p1', 'd4', 1200),
            ('p3', 'd1', 3000),
            ('p3', 'd4', 2000),
            ('p2', 'd4', 1500),
            ('p2', 'd1', -400),
            ('p2', 'd2', 2000);
        """
        )
        print("Sample data inserted.\n")


# Prints out all tables
# Not ideal for real world but there is only a few rows in each table
def view_all_tables(conn):
    with conn.cursor() as cur:
        print()
        print("===== PRODUCT TABLE =====")
        cur.execute("SELECT * FROM Product ORDER BY prodid;")
        rows = cur.fetchall()
        headers = [desc[0] for desc in cur.description]
        print(tabulate(rows, headers=headers, tablefmt="grid"))

        print()
        print("===== DEPOT TABLE =====")
        cur.execute("SELECT * FROM Depot ORDER BY depid;")
        rows = cur.fetchall()
        headers = [desc[0] for desc in cur.description]
        print(tabulate(rows, headers=headers, tablefmt="grid"))

        print()
        print("===== STOCK TABLE =====")
        cur.execute("SELECT * FROM Stock ORDER BY prodid, depid;")
        rows = cur.fetchall()
        headers = [desc[0] for desc in cur.description]
        print(tabulate(rows, headers=headers, tablefmt="grid"))

        print()


# Helper function that opens a connection, begins a transaction, calls a function
# commits the transaction or rollback
def run_transaction(fn, *args):
    conn = None
    try:
        conn = get_connection()

        # Atomicity
        # Turning this off makes PostgreSQL treat everything as a single transaction
        # If any statement fails we are able to rollback and undo the entire transaction
        # This also helps preserve consistency, because if any statement fails PostgresSQL
        # will revert the changes and the database with stay valid
        conn.autocommit = False

        # Isolation
        # This sets PostgreSQL strongest isolation level of SERIALIZABLE
        # This prevents dirty reads, non-repeatable reads, and phantom reads
        # This helps protect the database if multiple users are running operations at the same time
        conn.set_isolation_level(3)

        fn(conn, *args)

        # Durability
        # Because PostgreSQL is ACID compliant, calling commit guarantees the results survive
        # even if there a power loss, a crash, or a restart occurs
        conn.commit()
        print("Transaction committed.\n")

    except Exception as e:
        print("Error occurred, rolling back transaction.")
        print("Error:", e)
        if conn:
            conn.rollback()
        print()

    finally:
        if conn:
            conn.close()


# Task 1: Delete product p1 from Product and Stock
# (Stock rows removed due to ON DELETE CASCADE)
def delete_product(conn, prodid: str):
    with conn.cursor() as cur:
        print(f"Deleting product {prodid} from Product (and Stock via CASCADE)...")
        cur.execute("DELETE FROM Product WHERE prodid = %s", (prodid,))
        print(f"Rows deleted in Product: {cur.rowcount}")


# Task 2: Delete depot d1 from Depot and Stock
def delete_depot(conn, depid: str):
    with conn.cursor() as cur:
        print(f"Deleting depot {depid} from Depot (and Stock via CASCADE)...")
        cur.execute("DELETE FROM Depot WHERE depid = %s", (depid,))
        print(f"Rows deleted in Depot: {cur.rowcount}")


# Task 3: Product p1 changes to pp1 in Product and Stock
# ON UPDATE CASCADE updates Stock.prodid automatically
def rename_product(conn, old_prodid: str, new_prodid: str):
    with conn.cursor() as cur:
        print(
            f"Changing product id {old_prodid} -> {new_prodid} in Product (and Stock via CASCADE)..."
        )
        cur.execute(
            "UPDATE Product SET prodid = %s WHERE prodid = %s",
            (new_prodid, old_prodid),
        )
        print(f"Rows updated in Product: {cur.rowcount}")


# Task 4: Depot d1 changes to dd1 in Depot and Stock
# ON UPDATE CASCADE updates Stock.depid automatically
def rename_depot(conn, old_depid: str, new_depid: str):
    with conn.cursor() as cur:
        print(
            f"Changing depot id {old_depid} -> {new_depid} in Depot (and Stock via CASCADE)..."
        )
        cur.execute(
            "UPDATE Depot SET depid = %s WHERE depid = %s",
            (new_depid, old_depid),
        )
        print(f"Rows updated in Depot: {cur.rowcount}")


# Task 5: Add product (p100, cd, 5) in Product and (p100, d2, 50) in Stock
def insert_product_and_stock(
    conn, prodid: str, pname: str, price: int, depid: str, quantity: int
):
    with conn.cursor() as cur:
        print(f"Inserting product ({prodid}, {pname}, {price}) into Product...")
        cur.execute(
            "INSERT INTO Product (prodid, pname, price) VALUES (%s, %s, %s)",
            (prodid, pname, price),
        )

        print(f"Inserting stock ({prodid}, {depid}, {quantity}) into Stock...")
        cur.execute(
            "INSERT INTO Stock (prodid, depid, quantity) VALUES (%s, %s, %s)",
            (prodid, depid, quantity),
        )


# Task 6: Add depot (d100, Chicago, 100) in Depot and (p1, d100, 100) in Stock
def insert_depot_and_stock(
    conn, depid: str, addr: str, volume: int, prodid: str, quantity: int
):
    with conn.cursor() as cur:
        print(f"Inserting depot ({depid}, {addr}, {volume}) into Depot...")
        cur.execute(
            "INSERT INTO Depot (depid, addr, volume) VALUES (%s, %s, %s)",
            (depid, addr, volume),
        )

        print(f"Inserting stock ({prodid}, {depid}, {quantity}) into Stock...")
        cur.execute(
            "INSERT INTO Stock (prodid, depid, quantity) VALUES (%s, %s, %s)",
            (prodid, depid, quantity),
        )


def print_menu():
    print("======== CS623 Project - PostgreSQL Transactions ========")
    print("0. Create/Reset database")
    print("1. View all tables")
    print("2. Delete product p1")
    print("3. Delete depot d1")
    print("4. Rename product p1 -> pp1")
    print("5. Rename depot d1 -> dd1")
    print("6. Insert product p100 and stock (p100, d2, 50)")
    print("7. Insert depot d100 and stock (p1, d100, 100)")
    print("8. Exit")
    print("==========================================================")


def main():
    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "0":
            run_transaction(initalize_database)
        elif choice == "1":
            run_transaction(view_all_tables)
        elif choice == "2":
            run_transaction(delete_product, "p1")
        elif choice == "3":
            run_transaction(delete_depot, "d1")
        elif choice == "4":
            run_transaction(rename_product, "p1", "pp1")
        elif choice == "5":
            run_transaction(rename_depot, "d1", "dd1")
        elif choice == "6":
            run_transaction(insert_product_and_stock, "p100", "cd", 5, "d2", 50)
        elif choice == "7":
            run_transaction(insert_depot_and_stock, "d100", "Chicago", 100, "p1", 100)
        elif choice == "8":
            break
        else:
            print("Invalid choice.\n")


main()
