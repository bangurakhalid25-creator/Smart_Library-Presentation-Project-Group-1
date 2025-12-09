class Book:
    def __init__(self, db, book_id):
        self.db = db
        self.book_id = book_id
        # Load book info if needed
        query = "SELECT title, isbn, available FROM books WHERE book_id=%s"
        result = self.db.execute_query(query, (book_id,))
        if result:
            self.title, self.isbn, self.available = result[0]
        else:
            self.title = self.isbn = None
            self.available = 0

    def borrow_book(self, member_id):
        # Check max 3 loans per member
        query = "SELECT COUNT(*) FROM loans WHERE member_id=%s AND return_date IS NULL"
        count = self.db.execute_query(query, (member_id,))[0][0]
        if count >= 3 or self.available <= 0:
            return False

        # Insert loan
        loan_q = "INSERT INTO loans (book_id, member_id, borrow_date, due_date) VALUES (%s, %s, CURRENT_DATE, CURRENT_DATE + INTERVAL '7 days')"
        self.db.execute_non_query(loan_q, (self.book_id, member_id))

        # Decrease available
        update_q = "UPDATE books SET available = available - 1 WHERE book_id=%s"
        self.db.execute_non_query(update_q, (self.book_id,))
        return True

    def is_borrowed_by(self, member_id):
        """Check if this book is currently borrowed by the member."""
        query = "SELECT COUNT(*) FROM loans WHERE book_id=%s AND member_id=%s AND return_date IS NULL"
        result = self.db.execute_query(query, (self.book_id, member_id))
        return result[0][0] > 0


class Loan:
    def __init__(self, db):
        self.db = db

    def get_member_loans(self, member_id):
        query = """
        SELECT b.title, l.due_date
        FROM loans l
        JOIN books b ON l.book_id = b.book_id
        WHERE l.member_id=%s AND l.return_date IS NULL
        """
        return self.db.execute_query(query, (member_id,))

    def return_book(self, book_id):
        query1 = "UPDATE loans SET return_date=CURRENT_DATE WHERE book_id=%s AND return_date IS NULL"
        query2 = "UPDATE books SET available = available + 1 WHERE book_id=%s"
        self.db.execute_non_query(query1, (book_id,))
        self.db.execute_non_query(query2, (book_id,))

class BookClub:
    def __init__(self, db):
        self.db = db

    def get_clubs(self):
        return self.db.execute_query("SELECT club_id, name FROM book_clubs")

    def get_members(self, club_id):
        query = """
        SELECT m.first_name, m.last_name
        FROM club_members cm
        JOIN members m ON cm.member_id = m.member_id
        WHERE cm.club_id=%s
        """
        return self.db.execute_query(query, (club_id,))

    def join_club(self, member_id, club_id):
        query = "INSERT INTO club_members (club_id, member_id) VALUES (%s,%s) ON CONFLICT DO NOTHING"
        self.db.execute_non_query(query, (club_id, member_id))
class User:
    def __init__(self, user_id, first_name, last_name, email, role):
        self._user_id = user_id
        self._first_name = first_name
        self._last_name = last_name
        self._email = email
        self._role = role

    @property
    def user_id(self):
        return self._user_id

    @property
    def role(self):
        return self._role
class Member(User):
    def __init__(self, db, member_id):
        self.db = db
        q = "SELECT first_name, last_name, email, role FROM members WHERE member_id=%s"
        r = db.execute_query(q, (member_id,))[0]
        super().__init__(member_id, r[0], r[1], r[2], r[3])

    def active_loans(self):
        q = "SELECT COUNT(*) FROM loans WHERE member_id=%s AND return_date IS NULL"
        return self.db.execute_query(q, (self.user_id,))[0][0]
