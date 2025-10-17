from flask import Flask
import threading
from services.background_updater import background_csv_updater
from routes.main_routes import main_bp

# ========== Flask App Setup ==========
app = Flask(__name__)
app.register_blueprint(main_bp)

# ========== Entry Point ==========
if __name__ == "__main__":
    updater_thread = threading.Thread(target=background_csv_updater)
    updater_thread.daemon = True
    updater_thread.start()
    app.run(debug=True, use_reloader=False)