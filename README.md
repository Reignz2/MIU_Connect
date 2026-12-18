# MIU Connect

A database-driven student portal prototype built for **Metropolitan International University (MIU)** Computer Science coursework.

## Features
- **Authentication & Profile:** Session-based student login/logout with editable profile details and password updates stored in SQLite.
- **Consultation Booking:** Schedule 1-on-1 sessions with MIU lecturers (seeded with 13 sample lecturers), with past-date blocking, double-booking prevention, rescheduling (`Edit`), and cancellation.
- **Course Resources:** View and download verified course materials (`BCS_Syllabus.txt`, `OOP_Lecture_Notes.txt`) served from `static/files/`.
- **Announcements & Messaging:** Read department notices and send/manage direct academic inquiries to lecturers.
- **Project Teams:** Create, view, and remove coursework/study groups with member lists and project topics.

## Tech Stack
- **Backend:** Python 3, Flask
- **Database:** SQLite (`miu_connect.db`)
- **Frontend:** HTML5, CSS3, Jinja2 templates

## How to Run Locally
1. Clone the repository:
   ```bash
   git clone [https://github.com/Reignz2/MIU_Connect.git](https://github.com/Reignz2/MIU_Connect.git)
   cd MIU_Connect
