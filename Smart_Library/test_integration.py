# test_integration.py
from database import Database
import unittest
from PyQt5.QtWidgets import QApplication
from main import BookCatalogWindow

class TestGUIIntegration(unittest.TestCase):
    def setUp(self):
        self.app = QApplication([])
        self.db = Database('Smart_Library', 'user', 'password', 'localhost')
        self.window = BookCatalogWindow(self.db)

    def test_borrow_button(self):
        # Simulate clicking the borrow button
        self.window.on_borrow_button_clicked()
        # Check if the book is marked as borrowed in the database
        self.assertEqual(self.db.execute_query("SELECT available FROM books WHERE book_id = 1"), [(2,)])  # Adjust based on your setup

if __name__ == '__main__':
    unittest.main()