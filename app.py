import sqlite3
from flask import Flask, render_template, request, redirect, url_for
app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('miu_connect.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              lecturer TEXT NOT NULL,
              date TEXT NOT NULL,
              time_slot TEXT,
              reason TEXT NOT NULL,
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
              )
        ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            course TEXT NOT NULL,
            filename TEXT NOT NULL
            )
        ''')

    cursor.execute('SELECT COUNT(*) FROM resources')
    if cursor.fetchone()[0] == 0:
        sample_resources = [
            ('Operating Systems Past Papers 2025', 'Computer science', 'os_past_papers.pdf'),
            ('Database Normalization Guide', 'Database Systems', 'db_normalization.pdf'),
            ('Cisco VLSM Subnetting Cheat Sheet', 'Computer Networks', 'vlsm_guide.pdf')
        ]
        cursor.executemany('INSERT INTO resources (title, course, filename) VALUES (?, ?, ?)', sample_resources)
    conn.commit()
    conn.close()

@app.route('/')
@app.route('/index')
def home():
    conn = sqlite3.connect('miu_connect.db')
    cursor = conn.cursor()
    cursor.execute('SELECT lecturer, date, reason, created_at FROM bookings ORDER BY id DESC LIMIT 3')
    recent_bookings = cursor.fetchall()
    conn.close()
    return render_template('index.html', bookings=recent_bookings)

@app.route('/booking', methods=['GET', 'POST'])
def booking():
    lecturers = [
        {"id": "Mr-Kalinaki-Hussein", "name": "Mr. Kalinaki Hussein (Database Systems)"},
        {"id": "Dr-Jill", "name": "Dr. Jill (Operating Systems, Computer Repair and Maintainance)"},
        {"id": "Mrs-Rahmah", "name": "Mrs. Rahmah (Computational Mathematics)"},
        {"id": "Mr-Daglous", "name": "Mr. Daglous (Structured Programming)"},
        {"id": "Mr-Micheal", "name": "Mr. Micheal (Discrete Mathematics, System Analysis and Design)"},
        {"id": "Eng-Mubiru", "name": "Eng. Mubiru (Web Design Using Asp.Net)"},
        {"id": "Mr-Ivan", "name": "Mr. Ivan (Web Designing, Embedded Systems)"},
        {"id": "Mrs-Charlotte", "name": "Mrs. Charlotte (Research Methodolgy)"},
        {"id": "Mr-Emmanuel", "name": "Mr. Emmanuel (Computer Literacy)"},
        {"id": "Mr-Kenneth", "name": "Mr. Kenneth (Python)"},
        {"id": "Mr-Buyondo-Hamza", "name": "Mr. Buyondo Hamza (Entrepreneurship)"},
        {"id": "Mr-Arafat", "name": "Mr. Arafat SSekitto (Probability and Statistics)"},
        {"id": "Mr-Mulangira", "name": "Mr. Mulangira (Communication Skills)"}
    ]
    success = False
    if request.method == 'POST':
        lecturer = request.form.get('lecturer')
        date = request.form.get('date')
        time_slot = request.form.get('time')
        reason = request.form.get('reason')

        init_db()

        conn = sqlite3.connect('miu_connect.db')
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO bookings (lecturer, date, time_slot, reason) VALUES (?, ?, ?, ?)',
            (lecturer, date, time_slot, reason)
        )
        conn.commit()
        conn.close()
        print(f"Saved to DB: Lecturer - {lecturer}, Date - {date}, Time - {time_slot}, Reason - {reason}")

        success = True
    return render_template('booking.html', success=success, lecturers=lecturers)

@app.route('/my-bookings')
def my_bookings():
    conn = sqlite3.connect('miu_connect.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, lecturer, date, reason, created_at FROM bookings ORDER BY id DESC')
    bookings = cursor.fetchall()
    conn.close()
    return render_template('my_bookings.html', bookings=bookings)

@app.route('/delete-booking/<int:booking_id>', methods=['POST'])
def delete_booking(booking_id):
    conn = sqlite3.connect('miu_connect.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM bookings WHERE id = ?', (booking_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('my_bookings'))

@app.route('/resources')
def resources():
    conn = sqlite3.connect('miu_connect.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, title, course, filename FROM resources')
    all_resources = cursor.fetchall()
    conn.close()
    return render_template('resources.html', resources=all_resources)

@app.route('/messages')
def messages():
    return render_template('messages.html')

@app.route('/profile')
def profile():
    return render_template('profile.html')

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)