from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem

class BookClubWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Book Clubs")
        self.setGeometry(400, 200, 600, 400)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        self.label = QLabel("Book Clubs & Members")
        layout.addWidget(self.label)

        self.table = QTableWidget()
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_clubs()

    def load_clubs(self):
        query = "SELECT * FROM vw_active_clubs"
        data = self.db.execute_query(query)

        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Club Name", "Members"])
        self.table.setRowCount(len(data))

        for row, record in enumerate(data):
            for col, value in enumerate(record):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))
