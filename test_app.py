from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

if __name__ == '__main__':
    # host='0.0.0.0' tells Flask to listen to all network requests
    # port=8080 (or 5000) is the "door" through which others enter
    app.run(host='0.0.0.0', port=8080, debug=True)