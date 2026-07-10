from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "<h1>Hello! Server is working!</h1>"

@app.route('/test')
def test():
    return "Test page works!"

if __name__ == '__main__':
    app.run(debug=True, port=5000)