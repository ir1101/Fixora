"""Start the RSMS prototype on http://127.0.0.1:5000 for local use."""
from rsms import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
