from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QMessageBox
from models import Loan

class LibrarianLoansWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("All Active Loans")
        self.resize(700, 350)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Book ID", "Member ID", "Due Date"])

        self.return_btn = QPushButton("Mark as Returned")
        self.return_btn.clicked.connect(self.return_book)

        layout.addWidget(self.table)
        layout.addWidget(self.return_btn)
        self.setLayout(layout)

        self.load_loans()

    def load_loans(self):
        query = """
        SELECT book_id, member_id, due_date
        FROM loans WHERE return_date IS NULL
        """
        data = self.db.execute_query(query)

        self.table.setRowCount(len(data))
        for row, item in enumerate(data):
            for col, value in enumerate(item):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))

    def return_book(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Error", "Select a loan to return")
            return

        book_id = int(self.table.item(selected, 0).text())
        loan = Loan(self.db)
        loan.return_book(book_id)

        QMessageBox.information(self, "Success", "Book Returned")
        self.load_loans()
