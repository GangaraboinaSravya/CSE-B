from flask import Flask, render_template, request, redirect, url_for, session
from flask_mysqldb import MySQL
import MySQLdb.cursors
import re

app = Flask(__name__)
app.secret_key = 'devops_lab_2026'

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = '246Y1A0583'
app.config['MYSQL_DB'] = 'mydb'
app.config['MYSQL_PORT'] = 3306

mysql = MySQL(app)

# __________Login_____________
@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    message = ''

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            message = "Please enter Email and Password"
            return render_template('login.html', message=message)

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute(
            "SELECT * FROM user WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cursor.fetchone()

        if user:
            session['loggedin'] = True
            session['userid'] = user['userid']
            session['name'] = user['name']
            session['email'] = user['email']

            return render_template(
                'user.html',
                message="Login Successful",
                user=user
            )
        else:
            message = "Invalid Email or Password"

    return render_template('login.html', message=message)


# _________________Register___________________
@app.route('/register', methods=['GET', 'POST'])
def register():
    message = ''

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        if not name or not email or not password:
            message = "Please fill all fields"
            return render_template('register.html', message=message)

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        cursor.execute("SELECT * FROM user WHERE email=%s", (email,))
        account = cursor.fetchone()

        if account:
            message = "Account already exists!"
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            message = "Invalid Email Address"
        else:
            cursor.execute(
                "INSERT INTO user(name,email,password) VALUES(%s,%s,%s)",
                (name, email, password)
            )
            mysql.connection.commit()
            return redirect(url_for('login'))

    return render_template('register.html', message=message)


# ______________User_________________
@app.route('/user')
def user():
    if 'loggedin' in session:
        return render_template(
            'user.html',
            name=session['name'],
            email=session['email']
        )
    return redirect(url_for('login'))


# _____________Logout____________________
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)