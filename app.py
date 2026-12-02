from flask import Flask
from home_page import home_bp
from found_page import found_bp
from search_page import search_bp

app = Flask(__name__)
app.register_blueprint(home_bp)     
app.register_blueprint(found_bp)
app.register_blueprint(search_bp)
@app.route("/")
def home():
    return "Lost & Found is running!"
if __name__ == "__main__":
    app.run(debug=True)
