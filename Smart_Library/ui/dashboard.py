from PyQt5.QtCore import Qt

from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem, QMessageBox

class DashboardWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Librarian Dashboard")
        self.setGeometry(400,200,800,600)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.welcome_label = QLabel("Welcome Librarian")
        self.welcome_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.welcome_label)

        btn_layout = QHBoxLayout()
        self.view_books_btn = QPushButton("View Books")
        self.view_books_btn.clicked.connect(self.view_books)
        btn_layout.addWidget(self.view_books_btn)

        self.view_members_btn = QPushButton("View Members")
        self.view_members_btn.clicked.connect(self.view_members)
        btn_layout.addWidget(self.view_members_btn)

        self.view_loans_btn = QPushButton("View Loans")
        self.view_loans_btn.clicked.connect(self.view_loans)
        btn_layout.addWidget(self.view_loans_btn)
        self.club_button = QPushButton("Manage Clubs")
        self.club_button.clicked.connect(self.open_clubs)
        btn_layout.addWidget(self.club_button)
        self.stats_btn = QPushButton("Most Borrowed Books")
        self.stats_btn.clicked.connect(self.view_most_borrowed)
        btn_layout.addWidget(self.stats_btn)

  
        layout.addLayout(btn_layout)

        self.table = QTableWidget()
        layout.addWidget(self.table)

        self.setLayout(layout)
    def view_most_borrowed(self):
         data = self.db.execute_query("SELECT * FROM vw_most_borrowed_books")
         self.populate_table(data, ["Book Title", "Total Borrows"])

    def view_books(self):
        data = self.db.execute_query("SELECT book_id, title, isbn, available FROM books")
        self.populate_table(data, ["ID","Title","ISBN","Available"])

    def view_members(self):
        data = self.db.execute_query("SELECT member_id, first_name, last_name, email, role FROM members")
        self.populate_table(data, ["ID","First Name","Last Name","Email","Role"])
    def open_clubs(self):
         from ui.book_clubs import BookClubWindow
         self.clubs = BookClubWindow(self.db)
         self.clubs.show()

    def view_loans(self):
        query = """
        SELECT l.loan_id, b.title, m.first_name || ' ' || m.last_name AS member_name,
               l.borrow_date, l.due_date, l.return_date
        FROM loans l
        JOIN books b ON l.book_id = b.book_id
        JOIN members m ON l.member_id = m.member_id
        """
        data = self.db.execute_query(query)
        self.populate_table(data, ["Loan ID","Book","Member","Borrow Date","Due Date","Return Date"])

    def populate_table(self, data, headers):
        self.table.clear()
        self.table.setRowCount(len(data))
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)

        for row_idx, row in enumerate(data):
            for col_idx, item in enumerate(row):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(item)))
