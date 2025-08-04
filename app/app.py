from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({"message": "Welcome to the Flask API!"})

@app.route('/hello/<name>')
def hello(name):
    return jsonify({"message": f"Hello, {name}!"})

@app.route('/add', methods=['POST'])
def add():
    data = request.get_json()
    return jsonify({"result": data.get('a', 0) + data.get('b', 0)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
