DROP TABLE IF EXISTS Stock;
DROP TABLE IF EXISTS Product;
DROP TABLE IF EXISTS Depot;

CREATE TABLE Product (
    prodid VARCHAR(10) PRIMARY KEY,
    pname  VARCHAR(50) NOT NULL,
    price  FLOAT NOT NULL
);

CREATE TABLE Depot (
    depid  VARCHAR(10) PRIMARY KEY,
    addr   VARCHAR(50) NOT NULL,
    volume INT NOT NULL
);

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
