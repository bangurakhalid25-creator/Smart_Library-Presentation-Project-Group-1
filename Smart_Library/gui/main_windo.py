import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from models import Book, Member, Loan

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SmartLibrary")
        self.setGeometry(100, 100, 900, 600)
        self.init_ui()
    
    def init_ui(self):
        # Central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Menu bar
        menubar = self.menuBar()
        file_menu = menubar.addMenu('File')
        exit_action = QAction('Exit', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Tab widget
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # Create tabs
        self.create_books_tab()
        self.create_members_tab()
        self.create_loans_tab()
        self.create_dashboard_tab()
        
        # Status bar
        self.statusBar().showMessage('Ready')
    
    def create_dashboard_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Statistics
        stats_layout = QGridLayout()
        
        # Total books
        books_label = QLabel("Total Books:")
        books_count = QLabel(str(len(Book.get_all())))
        stats_layout.addWidget(books_label, 0, 0)
        stats_layout.addWidget(books_count, 0, 1)
        
        # Available books
        available_label = QLabel("Available Books:")
        available_count = QLabel(str(len(Book.get_available())))
        stats_layout.addWidget(available_label, 1, 0)
        stats_layout.addWidget(available_count, 1, 1)
        
        # Total members
        members_label = QLabel("Total Members:")
        members_count = QLabel(str(len(Member.get_all())))
        stats_layout.addWidget(members_label, 2, 0)
        stats_layout.addWidget(members_count, 2, 1)
        
        # Active loans
        loans_label = QLabel("Active Loans:")
        loans_count = QLabel(str(len(Loan.get_active())))
        stats_layout.addWidget(loans_label, 3, 0)
        stats_layout.addWidget(loans_count, 3, 1)
        
        layout.addLayout(stats_layout)
        layout.addStretch()
        
        self.tabs.addTab(tab, "Dashboard")
    
    def create_books_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Buttons
        button_layout = QHBoxLayout()
        add_button = QPushButton("Add Book")
        add_button.clicked.connect(self.add_book)
        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.refresh_books)
        button_layout.addWidget(add_button)
        button_layout.addWidget(refresh_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        # Table
        self.books_table = QTableWidget()
        self.books_table.setColumnCount(5)
        self.books_table.setHorizontalHeaderLabels(["ID", "Title", "Author", "ISBN", "Available"])
        layout.addWidget(self.books_table)
        
        self.refresh_books()
        self.tabs.addTab(tab, "Books")
    
    def create_members_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Buttons
        button_layout = QHBoxLayout()
        add_button = QPushButton("Add Member")
        add_button.clicked.connect(self.add_member)
        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.refresh_members)
        button_layout.addWidget(add_button)
        button_layout.addWidget(refresh_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        # Table
        self.members_table = QTableWidget()
        self.members_table.setColumnCount(4)
        self.members_table.setHorizontalHeaderLabels(["ID", "Student ID", "Name", "Email"])
        layout.addWidget(self.members_table)
        
        self.refresh_members()
        self.tabs.addTab(tab, "Members")
    
    def create_loans_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Buttons
        button_layout = QHBoxLayout()
        loan_button = QPushButton("Borrow Book")
        loan_button.clicked.connect(self.borrow_book)
        return_button = QPushButton("Return Book")
        return_button.clicked.connect(self.return_book)
        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.refresh_loans)
        button_layout.addWidget(loan_button)
        button_layout.addWidget(return_button)
        button_layout.addWidget(refresh_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        # Table
        self.loans_table = QTableWidget()
        self.loans_table.setColumnCount(6)
        self.loans_table.setHorizontalHeaderLabels(["ID", "Book", "Member", "Loan Date", "Return Date", "Status"])
        layout.addWidget(self.loans_table)
        
        self.refresh_loans()
        self.tabs.addTab(tab, "Loans")
    
    # === BOOK METHODS ===
    def refresh_books(self):
        books = Book.get_all()
        self.books_table.setRowCount(len(books))
        
        for i, book in enumerate(books):
            for j, value in enumerate(book):
                self.books_table.setItem(i, j, QTableWidgetItem(str(value)))
    
    def add_book(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Book")
        dialog.setModal(True)
        
        layout = QFormLayout(dialog)
        
        title_input = QLineEdit()
        author_input = QLineEdit()
        isbn_input = QLineEdit()
        
        layout.addRow("Title:", title_input)
        layout.addRow("Author ID:", author_input)
        layout.addRow("ISBN:", isbn_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(lambda: self.save_book(dialog, title_input, author_input, isbn_input))
        buttons.rejected.connect(dialog.reject)
        
        layout.addRow(buttons)
        dialog.exec_()
    
    def save_book(self, dialog, title_input, author_input, isbn_input):
        book = Book(
            title=title_input.text(),
            author_id=int(author_input.text()),
            isbn=isbn_input.text()
        )
        if book.save():
            QMessageBox.information(self, "Success", "Book added successfully!")
            dialog.accept()
            self.refresh_books()
    
    # === MEMBER METHODS ===
    def refresh_members(self):
        members = Member.get_all()
        self.members_table.setRowCount(len(members))
        
        for i, member in enumerate(members):
            for j, value in enumerate(member):
                self.members_table.setItem(i, j, QTableWidgetItem(str(value)))
    
    def add_member(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Member")
        dialog.setModal(True)
        
        layout = QFormLayout(dialog)
        
        student_id_input = QLineEdit()
        name_input = QLineEdit()
        email_input = QLineEdit()
        
        layout.addRow("Student ID:", student_id_input)
        layout.addRow("Name:", name_input)
        layout.addRow("Email:", email_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(lambda: self.save_member(dialog, student_id_input, name_input, email_input))
        buttons.rejected.connect(dialog.reject)
        
        layout.addRow(buttons)
        dialog.exec_()
    
    def save_member(self, dialog, student_id_input, name_input, email_input):
        member = Member(
            student_id=student_id_input.text(),
            name=name_input.text(),
            email=email_input.text()
        )
        if member.save():
            QMessageBox.information(self, "Success", "Member added successfully!")
            dialog.accept()
            self.refresh_members()
    
    # === LOAN METHODS ===
    def refresh_loans(self):
        loans = Loan.get_active()
        self.loans_table.setRowCount(len(loans))
        
        for i, loan in enumerate(loans):
            for j, value in enumerate(loan):
                self.loans_table.setItem(i, j, QTableWidgetItem(str(value)))
    
    def borrow_book(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Borrow Book")
        dialog.setModal(True)
        
        layout = QFormLayout(dialog)
        
        book_id_input = QLineEdit()
        member_id_input = QLineEdit()
        
        layout.addRow("Book ID:", book_id_input)
        layout.addRow("Member ID:", member_id_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(lambda: self.save_loan(dialog, book_id_input, member_id_input))
        buttons.rejected.connect(dialog.reject)
        
        layout.addRow(buttons)
        dialog.exec_()
    
    def save_loan(self, dialog, book_id_input, member_id_input):
        loan = Loan(
            book_id=int(book_id_input.text()),
            member_id=int(member_id_input.text())
        )
        if loan.save():
            # Update book availability
            from database.connection import Database
            db = Database()
            db.execute("UPDATE books SET available=FALSE WHERE book_id=%s", (loan.book_id,))
            QMessageBox.information(self, "Success", "Book borrowed successfully!")
            dialog.accept()
            self.refresh_loans()
    
    def return_book(self):
        selected = self.loans_table.currentRow()
        if selected >= 0:
            loan_id = int(self.loans_table.item(selected, 0).text())
            book_id = int(self.loans_table.item(selected, 1).text())
            
            loan = Loan(loan_id=loan_id, book_id=book_id)
            if loan.return_book():
                QMessageBox.information(self, "Success", "Book returned successfully!")
                self.refresh_loans()