ALTER TABLE books
ADD COLUMN author_id INTEGER REFERENCES authors(author_id) ON DELETE SET NULL;


-- Create authors table
CREATE TABLE IF NOT EXISTS authors (
    author_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100)
);

-- Create books table
CREATE TABLE IF NOT EXISTS books (
    book_id SERIAL PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    isbn VARCHAR(13) UNIQUE NOT NULL,
    available INTEGER NOT NULL CHECK (available >= 0)
);

-- Create members table
CREATE TABLE IF NOT EXISTS members (
    member_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    role VARCHAR(10) CHECK (role IN ('Member', 'Librarian'))
);

-- Create loans table
CREATE TABLE IF NOT EXISTS loans (
    loan_id SERIAL PRIMARY KEY,
    book_id INTEGER REFERENCES books(book_id) ON DELETE CASCADE,
    member_id INTEGER REFERENCES members(member_id) ON DELETE CASCADE,
    borrow_date DATE DEFAULT CURRENT_DATE,
    due_date DATE,
    return_date DATE
);

-- Create book_clubs table
CREATE TABLE IF NOT EXISTS book_clubs (
    club_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT
);

-- Insert sample data into authors table
INSERT INTO authors (first_name, last_name, email) VALUES
('Khadeejah', 'Smith', 'khadeejah@email.com'),
('Annie', 'Johnson', 'annie@email.com'),
('Joseph', 'Williams', 'joseph@email.com');

-- Insert sample data into books table
INSERT INTO books (title, isbn, available) VALUES
('Sierra Leone History', '111', 3),
('Python Programming', '222', 2),
('Database Design', '333', 4);

-- Insert sample data into members table
INSERT INTO members (first_name, last_name, email, phone, role) VALUES
('Alice', 'Kargbo', 'alice@student.limkokwing.com', '+232111', 'Member'),
('Bob', 'Kamara', 'bob@student.limkokwing.com', '+232222', 'Member'),
('Carol', 'Sesay', 'carol@limkokwing.com', '+232333', 'Librarian');

-- Insert sample data into loans table
INSERT INTO loans (book_id, member_id, borrow_date, due_date) VALUES
(1, 1, CURRENT_DATE - INTERVAL '3 days', CURRENT_DATE + INTERVAL '4 days'),
(2, 2, CURRENT_DATE - INTERVAL '9 days', CURRENT_DATE - INTERVAL '2 days');

-- Advanced Trigger to handle book availability
CREATE OR REPLACE FUNCTION trg_after_loan()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.return_date IS NOT NULL THEN
        UPDATE books SET available = available + 1 WHERE book_id = NEW.book_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_loan_return
AFTER UPDATE OF return_date ON loans
FOR EACH ROW
EXECUTE FUNCTION trg_after_loan();CREATE TABLE IF NOT EXISTS club_members (
    club_id INTEGER REFERENCES book_clubs(club_id) ON DELETE CASCADE,
    member_id INTEGER REFERENCES members(member_id) ON DELETE CASCADE,
    join_date DATE DEFAULT CURRENT_DATE,
    PRIMARY KEY (club_id, member_id)
);

CREATE TABLE IF NOT EXISTS club_members (
    club_id INTEGER REFERENCES book_clubs(club_id) ON DELETE CASCADE,
    member_id INTEGER REFERENCES members(member_id) ON DELETE CASCADE,
    join_date DATE DEFAULT CURRENT_DATE,
    PRIMARY KEY (club_id, member_id)
);
CREATE OR REPLACE FUNCTION set_due_date()
RETURNS TRIGGER AS $$
BEGIN
    NEW.due_date := NEW.borrow_date + INTERVAL '7 days';
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_set_due_date ON loans;

CREATE TRIGGER trg_set_due_date
BEFORE INSERT ON loans
FOR EACH ROW
EXECUTE FUNCTION set_due_date();

CREATE OR REPLACE FUNCTION trg_loan_stock()
RETURNS TRIGGER AS $$
BEGIN
    -- When borrowing
    IF TG_OP = 'INSERT' THEN
        UPDATE books
        SET available = available - 1
        WHERE book_id = NEW.book_id;
    END IF;

    -- When returning
    IF TG_OP = 'UPDATE' AND NEW.return_date IS NOT NULL THEN
        UPDATE books
        SET available = available + 1
        WHERE book_id = NEW.book_id;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_loan_stock ON loans;

CREATE TRIGGER trg_loan_stock
AFTER INSERT OR UPDATE ON loans
FOR EACH ROW
EXECUTE FUNCTION trg_loan_stock();

CREATE OR REPLACE FUNCTION check_overdue_books()
RETURNS TABLE (
    loan_id INTEGER,
    member_id INTEGER,
    book_id INTEGER,
    due_date DATE,
    days_overdue INTEGER
) AS $$
BEGIN
    RETURN QUERY
    SELECT loan_id, member_id, book_id, due_date,
           CURRENT_DATE - due_date AS days_overdue
    FROM loans
    WHERE return_date IS NULL
    AND due_date < CURRENT_DATE;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE VIEW vw_books_borrowed AS
SELECT
    m.first_name,
    m.last_name,
    b.title,
    l.borrow_date,
    l.due_date,
    l.return_date
FROM loans l
JOIN members m ON l.member_id = m.member_id
JOIN books b ON l.book_id = b.book_id;

CREATE OR REPLACE VIEW vw_most_borrowed_books AS
SELECT
    b.title,
    COUNT(l.loan_id) AS total_borrows
FROM books b
JOIN loans l ON b.book_id = l.book_id
GROUP BY b.title
ORDER BY total_borrows DESC;

CREATE OR REPLACE VIEW vw_club_members AS
SELECT
    bc.name AS club_name,
    m.first_name,
    m.last_name
FROM club_members cm
JOIN book_clubs bc ON cm.club_id = bc.club_id
JOIN members m ON cm.member_id = m.member_id;
-- DATA INTEGRITY QUERIES FOR PRESENTATAION
-- 1. Retrieve all books and availability
SELECT title, available FROM books;

-- 2. Find books by specific author
SELECT b.title, a.first_name, a.last_name
FROM books b
JOIN authors a ON b.author_id = a.author_id
WHERE a.last_name = 'Smith';

-- 3. List members in a specific book club
SELECT m.first_name, m.last_name, bc.name
FROM club_members cm
JOIN members m ON cm.member_id = m.member_id
JOIN book_clubs bc ON cm.club_id = bc.club_id
WHERE bc.name = 'Science Readers';

-- 4. Track currently borrowed books
SELECT * FROM vw_books_borrowed
WHERE return_date IS NULL;
