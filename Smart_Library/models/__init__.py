from datetime import datetime
from database.connection import Database

db = Database()

class Book:
    def __init__(self, book_id=None, title="", author_id=None, isbn="", available=True):
        self.book_id = book_id
        self.title = title
        self.author_id = author_id
        self.isbn = isbn
        self.available = available
    
    def save(self):
        if self.book_id:
            query = """
                UPDATE books 
                SET title=%s, author_id=%s, isbn=%s, available=%s 
                WHERE book_id=%s
            """
            params = (self.title, self.author_id, self.isbn, self.available, self.book_id)
        else:
            query = """
                INSERT INTO books (title, author_id, isbn, available) 
                VALUES (%s, %s, %s, %s) RETURNING book_id
            """
            params = (self.title, self.author_id, self.isbn, self.available)
        
        result = db.execute(query, params)
        if result and not self.book_id:
            self.book_id = db.cur.fetchone()[0]
        return True if result else False
    
    @staticmethod
    def get_all():
        query = """
            SELECT b.*, a.name as author_name 
            FROM books b 
            LEFT JOIN authors a ON b.author_id = a.author_id
        """
        return db.execute(query)
    
    @staticmethod
    def get_available():
        query = "SELECT * FROM books WHERE available = TRUE"
        return db.execute(query)
    
    def delete(self):
        if self.book_id:
            query = "DELETE FROM books WHERE book_id = %s"
            return db.execute(query, (self.book_id,))
        return False
class Member:
    def __init__(self, member_id=None, student_id="", name="", email=""):
        self.member_id = member_id
        self.student_id = student_id
        self.name = name
        self.email = email
    
    def save(self):
        if self.member_id:
            query = """
                UPDATE members 
                SET student_id=%s, name=%s, email=%s 
                WHERE member_id=%s
            """
            params = (self.student_id, self.name, self.email, self.member_id)
        else:
            query = """
                INSERT INTO members (student_id, name, email) 
                VALUES (%s, %s, %s) RETURNING member_id
            """
            params = (self.student_id, self.name, self.email)
        
        result = db.execute(query, params)
        if result and not self.member_id:
            self.member_id = db.cur.fetchone()[0]
        return True if result else False
    
    @staticmethod
    def get_all():
        query = "SELECT * FROM members"
        return db.execute(query)
    
    def delete(self):
        if self.member_id:
            query = "DELETE FROM members WHERE member_id = %s"
            return db.execute(query, (self.member_id,))
        return False

class Loan:
    def __init__(self, loan_id=None, book_id=None, member_id=None, loan_date=None, return_date=None, status="BORROWED"):
        self.loan_id = loan_id
        self.book_id = book_id
        self.member_id = member_id
        self.loan_date = loan_date or datetime.now().date()
        self.return_date = return_date
        self.status = status
    
    def save(self):
        query = """
            INSERT INTO loans (book_id, member_id, loan_date, return_date, status) 
            VALUES (%s, %s, %s, %s, %s) RETURNING loan_id
        """
        params = (self.book_id, self.member_id, self.loan_date, self.return_date, self.status)
        
        result = db.execute(query, params)
        if result:
            self.loan_id = db.cur.fetchone()[0]
        return True if result else False
    
    def return_book(self):
        query = """
            UPDATE loans 
            SET return_date=CURRENT_DATE, status='RETURNED' 
            WHERE loan_id=%s
        """
        if db.execute(query, (self.loan_id,)):
            # Mark book as available
            db.execute("UPDATE books SET available=TRUE WHERE book_id=%s", (self.book_id,))
            return True
        return False
    
    @staticmethod
    def get_active():
        query = """
            SELECT l.*, m.name as member_name, b.title as book_title 
            FROM loans l
            JOIN members m ON l.member_id = m.member_id
            JOIN books b ON l.book_id = b.book_id
            WHERE l.status = 'BORROWED'
        """
        return db.execute(query)


