import webbrowser
from threading import Timer
from alcohol_test_assigner import app  # assuming your main script is named alcohol_test_assigner.py

def open_browser():
    webbrowser.open_new("http://localhost:5000")

if __name__ == "__main__":
    Timer(1, open_browser).start()
    app.run()
