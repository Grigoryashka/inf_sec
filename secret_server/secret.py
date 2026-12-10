from flask import Flask
app = Flask(__name__)

@app.route('/internal/admin/secrets')
def secrets():
    return "CRITICAL_DATA:\nDB_PASSWORD=super_secret_root_pass_123\nAWS_KEY=AKIAIOSFODNN7EXAMPLE"

if __name__ == '__main__':
    app.run(port=8080)