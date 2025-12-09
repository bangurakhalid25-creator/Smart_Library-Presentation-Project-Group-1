-- Create database
CREATE DATABASE smartlibrary;

-- Connect to database
\c smartlibrary

-- Create tables
CREATE TABLE IF NOT EXISTS authors (
    author_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS books (
    book_id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    author_id INTEGER REFERENCES authors(author_id),
    isbn VARCHAR(20) UNIQUE,
    available BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS members (
    member_id SERIAL PRIMARY KEY,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS loans (
    loan_id SERIAL PRIMARY KEY,
    book_id INTEGER REFERENCES books(book_id),
    member_id INTEGER REFERENCES members(member_id),
    loan_date DATE DEFAULT CURRENT_DATE,
    return_date DATE,
    status VARCHAR(20) DEFAULT 'BORROWED'
);

-- Sample data
INSERT INTO authors (name) VALUES 
('J.K. Rowling'),
('George Orwell'),
('Jane Austen');

INSERT INTO books (title, author_id, isbn, available) VALUES
('Harry Potter', 1, '9780747532743', true),
('1984', 2, '9780451524935', true),
('Pride and Prejudice', 3, '9780141439518', true);

INSERT INTO members (student_id, name, email) VALUES
('LKW1001', 'John Smith', 'john@limkokwing.edu.my'),
('LKW1002', 'Sarah Lee', 'sarah@limkokwing.edu.my');