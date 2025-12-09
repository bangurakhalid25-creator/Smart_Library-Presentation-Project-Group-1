from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QMessageBox
from models import Loan

class MyLoansWindow(QWidget):
    def __init__(self, db, member_id):
        super().__init__()
        self.db = db
        self.member_id = member_id
        self.setWindowTitle("My Loans")
        self.resize(600, 400)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Loan ID", "Book Title", "Due Date"])

        self.return_btn = QPushButton("Return Selected Book")
        self.return_btn.clicked.connect(self.return_book)

        layout.addWidget(self.table)
        layout.addWidget(self.return_btn)
        self.setLayout(layout)

        self.load_loans()

    def load_loans(self):
        loan = Loan(self.db)
        data = loan.get_member_loans(self.member_id)

        self.table.setRowCount(len(data))
        for row, rec in enumerate(data):
            for col, val in enumerate(rec):
                self.table.setItem(row, col, QTableWidgetItem(str(val)))

    def return_book(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Error", "Select a book to return")
            return

        loan_id = int(self.table.item(row, 0).text())
        loan = Loan(self.db)
        loan.return_book_by_loan_id(loan_id)

        QMessageBox.information(self, "Returned", "Book returned successfully")
        self.load_loans()
