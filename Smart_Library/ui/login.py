# login.py
from PyQt5.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox

class LoginWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Login")
        self.setGeometry(500,300,300,200)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.title = QLabel("SmartLibrary System")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter Email")
        self.login_btn = QPushButton("Login")
        self.login_btn.clicked.connect(self.login)
        layout.addWidget(self.title)
        layout.addWidget(self.username_input)
        layout.addWidget(self.login_btn)
        self.setLayout(layout)

    def login(self):
        email = self.username_input.text().strip()
        query = "SELECT member_id, role FROM members WHERE email=%s"
        result = self.db.execute_query(query, (email,))
        if result:
            member_id, role = result[0]
            QMessageBox.information(self, "Success", f"Login successful as {role}")
            if role.lower() == "member":
                from ui.book_catalog import BookCatalogWindow
                self.catalog = BookCatalogWindow(self.db, member_id)
                self.catalog.show()
            else:
                from ui.dashboard import DashboardWindow

                self.dashboard = DashboardWindow(self.db)
                self.dashboard.show()
        else:
            QMessageBox.warning(self, "Error", "Invalid email")
