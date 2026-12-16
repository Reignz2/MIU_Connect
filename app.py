import sqlite3
from datetime import date as dt_date, datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'miu_connect_secret_key_2026'

DB_NAME = 'miu_connect.db'

LECTURERS = [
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

TIME_SLOTS = [
    "10:00 AM - 11:00 AM",
    "2:00 PM - 3:00 PM",
    "4:00 PM - 5:00 PM"
]


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # 1. Bookings table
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

    # 2. Resources table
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
            ('BCS Web Systems & Database Syllabus', 'Computer Science', 'BCS_Syllabus.txt'),
            ('Object-Oriented & Systems Lecture Notes', 'Software Engineering', 'OOP_Lecture_Notes.txt')
        ]
        cursor.executemany(
            'INSERT INTO resources (title, course, filename) VALUES (?, ?, ?)',
            sample_resources
        )

    # 3. Faculty Announcements table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            sender TEXT NOT NULL,
            body TEXT NOT NULL,
            posted_at TEXT NOT NULL
        )
    ''')

    cursor.execute('SELECT COUNT(*) FROM messages')
    if cursor.fetchone()[0] == 0:
        sample_messages = [
            (
                'Mid-term Exam Schedule Update',
                'Office of the Academic Registrar',
                'Please note that the upcoming Year 2 semester exams have been adjusted to start next week Monday. Check your department portal for the full timetable.',
                'Yesterday, 4:30 PM'
            ),
            (
                'Software Engineering Group Brief',
                'Dr. Jill',
                'Ensure all project proposals for the 10th-anniversary exhibition are submitted through the GRC office before the deadline.',
                'Oct 6, 10:15 AM'
            ),
            (
                'Networking Lab Consultation Change',
                'Mr. Twaha',
                "Today's afternoon consultation session has been moved to Thursday due to the Cisco Packet Tracer practical workshop session.",
                'Oct 5, 9:00 AM'
            )
        ]
        cursor.executemany(
            'INSERT INTO messages (title, sender, body, posted_at) VALUES (?, ?, ?, ?)',
            sample_messages
        )

    # 4. Student-to-Lecturer Direct Messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS student_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient TEXT NOT NULL,
            subject TEXT NOT NULL,
            body TEXT NOT NULL,
            sent_at TEXT NOT NULL
        )
    ''')

    # 5. Project Teams / Groups table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS groups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_name TEXT NOT NULL,
            course TEXT NOT NULL,
            members TEXT NOT NULL,
            topic TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')

    cursor.execute('SELECT COUNT(*) FROM groups')
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            'INSERT INTO groups (group_name, course, members, topic, created_at) VALUES (?, ?, ?, ?, ?)',
            (
                'Group 29 - NetOps',
                'Computer Networks',
                'Kazibwe Amuza, Nakibirige Faridah, Kizito Shafik, Waiswa Umar',
                'Enterprise VLSM Subnetting & Routing Simulation',
                'Dec 16, 2026'
            )
        )

    # 6. Student Profile table (with password column for login)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS profile (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            fullname TEXT NOT NULL,
            email TEXT NOT NULL,
            program TEXT NOT NULL,
            year_sem TEXT NOT NULL,
            password TEXT NOT NULL DEFAULT 'miu2026'
        )
    ''')

    # Add password column if upgrading an existing profile table
    cursor.execute("PRAGMA table_info(profile)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'password' not in columns:
        cursor.execute("ALTER TABLE profile ADD COLUMN password TEXT NOT NULL DEFAULT 'miu2026'")

    cursor.execute('SELECT COUNT(*) FROM profile')
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            'INSERT INTO profile (id, fullname, email, program, year_sem, password) VALUES (1, ?, ?, ?, ?, ?)',
            (
                'Kazibwe Amuza',
                'kazibwe.amuza@miu.ac.ug',
                'Bachelor of Computer Science (Weekend Program)',
                'Year 2, Semester 1',
                'miu2026'
            )
        )

    conn.commit()
    conn.close()


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/login', methods=['GET', 'POST'])
def login():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT email, password FROM profile WHERE id = 1')
    student = cursor.fetchone()
    conn.close()

    error = None
    default_email = student['email'] if student else 'kazibwe.amuza@miu.ac.ug'

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if student and email.lower() == student['email'].lower() and password == student['password']:
            session['logged_in'] = True
            return redirect(url_for('home'))
        else:
            error = "Invalid university email or password. (Default password: miu2026)"

    return render_template('login.html', error=error, default_email=default_email)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/')
@app.route('/index')
@login_required
def home():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'SELECT lecturer, date, time_slot, reason FROM bookings ORDER BY id DESC LIMIT 3'
    )
    recent_bookings = cursor.fetchall()
    cursor.execute('SELECT fullname, program FROM profile WHERE id = 1')
    student = cursor.fetchone()
    conn.close()
    return render_template('index.html', bookings=recent_bookings, student=student)


@app.route('/booking', methods=['GET', 'POST'])
@login_required
def booking():
    success = False
    error = None
    today = dt_date.today().isoformat()

    if request.method == 'POST':
        lecturer = request.form.get('lecturer', '').strip()
        date = request.form.get('date', '').strip()
        time_slot = request.form.get('time', '').strip()
        reason = request.form.get('reason', '').strip()

        if not lecturer or not date or not time_slot or not reason:
            error = "All fields are required to schedule a consultation."
        elif date < today:
            error = "You cannot book a consultation for a past date. Please choose today or a future date."
        else:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(
                'SELECT id FROM bookings WHERE lecturer = ? AND date = ? AND time_slot = ?',
                (lecturer, date, time_slot)
            )
            existing = cursor.fetchone()
            if existing:
                error = f"{lecturer} is already booked on {date} at {time_slot}. Please pick a different time slot or date."
            else:
                cursor.execute(
                    'INSERT INTO bookings (lecturer, date, time_slot, reason) VALUES (?, ?, ?, ?)',
                    (lecturer, date, time_slot, reason)
                )
                conn.commit()
                success = True
            conn.close()

    return render_template('booking.html', success=success, error=error, lecturers=LECTURERS, today=today)


@app.route('/my-bookings')
@login_required
def my_bookings():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'SELECT id, lecturer, date, time_slot, reason, created_at FROM bookings ORDER BY id DESC'
    )
    bookings = cursor.fetchall()
    conn.close()
    return render_template('my_bookings.html', bookings=bookings)


@app.route('/edit-booking/<int:booking_id>', methods=['GET', 'POST'])
@login_required
def edit_booking(booking_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT id, lecturer, date, time_slot, reason FROM bookings WHERE id = ?', (booking_id,))
    item = cursor.fetchone()

    if not item:
        conn.close()
        return redirect(url_for('my_bookings'))

    error = None
    today = dt_date.today().isoformat()

    if request.method == 'POST':
        lecturer = request.form.get('lecturer', '').strip()
        date = request.form.get('date', '').strip()
        time_slot = request.form.get('time', '').strip()
        reason = request.form.get('reason', '').strip()

        if not lecturer or not date or not time_slot or not reason:
            error = "All fields are required."
        elif date < today:
            error = "You cannot reschedule a consultation to a past date."
        else:
            cursor.execute(
                'SELECT id FROM bookings WHERE lecturer = ? AND date = ? AND time_slot = ? AND id != ?',
                (lecturer, date, time_slot, booking_id)
            )
            conflict = cursor.fetchone()
            if conflict:
                error = f"{lecturer} is already booked on {date} at {time_slot}. Choose another slot."
            else:
                cursor.execute(
                    'UPDATE bookings SET lecturer = ?, date = ?, time_slot = ?, reason = ? WHERE id = ?',
                    (lecturer, date, time_slot, reason, booking_id)
                )
                conn.commit()
                conn.close()
                return redirect(url_for('my_bookings'))

    conn.close()
    return render_template(
        'edit_booking.html',
        booking=item,
        lecturers=LECTURERS,
        time_slots=TIME_SLOTS,
        today=today,
        error=error
    )


@app.route('/delete-booking/<int:booking_id>', methods=['POST'])
@login_required
def delete_booking(booking_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM bookings WHERE id = ?', (booking_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('my_bookings'))


@app.route('/resources')
@login_required
def resources():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT id, title, course, filename FROM resources')
    all_resources = cursor.fetchall()
    conn.close()
    return render_template('resources.html', resources=all_resources)


@app.route('/messages', methods=['GET', 'POST'])
@login_required
def messages():
    conn = get_db()
    cursor = conn.cursor()
    sent = False

    if request.method == 'POST':
        recipient = request.form.get('recipient', '').strip()
        subject = request.form.get('subject', '').strip()
        body = request.form.get('body', '').strip()

        if recipient and subject and body:
            sent_at = datetime.now().strftime('%b %d, %Y %I:%M %p')
            cursor.execute(
                'INSERT INTO student_messages (recipient, subject, body, sent_at) VALUES (?, ?, ?, ?)',
                (recipient, subject, body, sent_at)
            )
            conn.commit()
            sent = True

    cursor.execute('SELECT id, title, sender, body, posted_at FROM messages ORDER BY id DESC')
    announcements = cursor.fetchall()
    cursor.execute('SELECT id, recipient, subject, body, sent_at FROM student_messages ORDER BY id DESC')
    sent_messages = cursor.fetchall()
    conn.close()
    return render_template(
        'messages.html',
        messages=announcements,
        sent_messages=sent_messages,
        lecturers=LECTURERS,
        sent=sent
    )


@app.route('/delete-message/<int:msg_id>', methods=['POST'])
@login_required
def delete_message(msg_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM student_messages WHERE id = ?', (msg_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('messages'))


@app.route('/groups', methods=['GET', 'POST'])
@login_required
def groups():
    conn = get_db()
    cursor = conn.cursor()
    created = False

    if request.method == 'POST':
        group_name = request.form.get('group_name', '').strip()
        course = request.form.get('course', '').strip()
        members = request.form.get('members', '').strip()
        topic = request.form.get('topic', '').strip()

        if group_name and course and members and topic:
            created_at = datetime.now().strftime('%b %d, %Y')
            cursor.execute(
                'INSERT INTO groups (group_name, course, members, topic, created_at) VALUES (?, ?, ?, ?, ?)',
                (group_name, course, members, topic, created_at)
            )
            conn.commit()
            created = True

    cursor.execute('SELECT id, group_name, course, members, topic, created_at FROM groups ORDER BY id DESC')
    all_groups = cursor.fetchall()
    conn.close()
    return render_template('groups.html', groups=all_groups, created=created)


@app.route('/delete-group/<int:group_id>', methods=['POST'])
@login_required
def delete_group(group_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM groups WHERE id = ?', (group_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('groups'))


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    conn = get_db()
    cursor = conn.cursor()
    saved = False

    if request.method == 'POST':
        fullname = request.form.get('fullname', '').strip()
        email = request.form.get('email', '').strip()
        program = request.form.get('program', '').strip()
        year_sem = request.form.get('year', '').strip()
        new_password = request.form.get('password', '').strip()

        if fullname and email:
            if new_password:
                cursor.execute(
                    'UPDATE profile SET fullname = ?, email = ?, program = ?, year_sem = ?, password = ? WHERE id = 1',
                    (fullname, email, program, year_sem, new_password)
                )
            else:
                cursor.execute(
                    'UPDATE profile SET fullname = ?, email = ?, program = ?, year_sem = ? WHERE id = 1',
                    (fullname, email, program, year_sem)
                )
            conn.commit()
            saved = True

    cursor.execute('SELECT fullname, email, program, year_sem FROM profile WHERE id = 1')
    student = cursor.fetchone()
    conn.close()
    return render_template('profile.html', student=student, saved=saved)


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)