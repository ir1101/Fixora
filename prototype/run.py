"""Start the RSMS prototype on http://127.0.0.1:5000 for local use.

Set RSMS_DEBUG=1 for the Flask debugger. Never turn it on when phones on the shop Wi-Fi can
reach the app, because the debugger runs any code typed into it.
"""
import os

from rsms import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("RSMS_DEBUG") == "1")
