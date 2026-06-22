
import sys
import os


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.app import BakeryApp

if __name__ == "__main__":
    app = BakeryApp()
    app.mainloop()
