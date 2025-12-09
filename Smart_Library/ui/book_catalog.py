from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QMessageBox, QLineEdit, QComboBox
from PyQt5.QtCore import Qt
from models import Book

class BookCatalogWindow(QWidget):
    def __init__(self, db, member_id):
        super().__init__()
        self.db = db
        self.member_id = member_id
        self.setWindowTitle("Book Catalog")
        self.setGeometry(400, 200, 800, 600)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        self.welcome_label = QLabel("Welcome Member")
        self.welcome_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.welcome_label)

        # Filter + sort
        self.filter_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by title or ISBN")
        self.search_input.textChanged.connect(self.apply_filter)
        self.filter_layout.addWidget(self.search_input)

        self.sort_box = QComboBox()
        self.sort_box.addItems(["ID Asc", "ID Desc", "Title Asc", "Title Desc", "Available"])
        self.sort_box.currentIndexChanged.connect(self.apply_filter)
        self.filter_layout.addWidget(self.sort_box)

        layout.addLayout(self.filter_layout)

        # Table
        self.table = QTableWidget()
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_books()

    def apply_filter(self):
        try:
            query = "SELECT book_id, title, isbn, available FROM books"
            filter_text = self.search_input.text()
            sort_option = self.sort_box.currentText()

            if filter_text:
                query += f" WHERE title ILIKE '%{filter_text}%' OR isbn::text ILIKE '%{filter_text}%'"

            if sort_option == "ID Asc":
                query += " ORDER BY book_id ASC"
            elif sort_option == "ID Desc":
                query += " ORDER BY book_id DESC"
            elif sort_option == "Title Asc":
                query += " ORDER BY title ASC"
            elif sort_option == "Title Desc":
                query += " ORDER BY title DESC"
            elif sort_option == "Available":
                query += " ORDER BY available DESC"

            data = self.db.execute_query(query)
            self.populate_table(data)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load books: {e}")

    def load_books(self):
        try:
            query = "SELECT book_id, title, isbn, available FROM books ORDER BY title"
            data = self.db.execute_query(query)
            self.populate_table(data)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load books: {e}")

    def populate_table(self, data):
        self.table.clear()
        self.table.setRowCount(len(data))
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID","Title","ISBN","Available","Action"])

        for row_idx, row in enumerate(data):
            for col_idx, item in enumerate(row):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(item)))

            book = Book(self.db, row[0])
            if book.is_borrowed_by(self.member_id):
                btn = QPushButton("Return")
                btn.clicked.connect(lambda checked, book_id=row[0]: self.return_book(book_id))
            else:
                btn = QPushButton("Borrow")
                btn.clicked.connect(lambda checked, book_id=row[0]: self.borrow_book(book_id))

            self.table.setCellWidget(row_idx, 4, btn)

    def borrow_book(self, book_id):
        book = Book(self.db, book_id)
        if book.borrow_book(self.member_id):
            QMessageBox.information(self, "Success", "Book borrowed successfully!")
        else:
            QMessageBox.warning(self, "Error", "Cannot borrow book (max loans or unavailable).")
        self.load_books()

    def return_book(self, book_id):
        q = """
        UPDATE loans SET return_date=CURRENT_DATE
        WHERE book_id=%s AND member_id=%s AND return_date IS NULL
        """
        self.db.execute_non_query(q, (book_id, self.member_id))

        q2 = "UPDATE books SET available = available + 1 WHERE book_id=%s"
        self.db.execute_non_query(q2, (book_id,))

        QMessageBox.information(self, "Returned", "Book returned successfully!")
        self.load_books()
