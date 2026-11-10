from flask import Flask
app = Flask(__name__)

@app.route("/")
def hello():
    return "<h1>Hello World</h1><p>CS348 Project — Stage 1: updated text</p>"

if __name__ == "__main__":
    app.run(debug=True)