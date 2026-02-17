from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
import sqlite3
import os
from datetime import datetime, timedelta
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database initialization
def init_db():
    conn = sqlite3.connect('notes.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        theme TEXT DEFAULT 'light',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Categories table
    c.execute('''CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        name TEXT NOT NULL,
        color TEXT DEFAULT '#667eea',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    # Notes table
    c.execute('''CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        category_id INTEGER,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        color TEXT DEFAULT '#ffffff',
        pinned INTEGER DEFAULT 0,
        archived INTEGER DEFAULT 0,
        reminder TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (category_id) REFERENCES categories(id)
    )''')
    
    # Tags table
    c.execute('''CREATE TABLE IF NOT EXISTS tags (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        note_id INTEGER,
        tag TEXT NOT NULL,
        FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
    )''')
    
    # Shared notes table
    c.execute('''CREATE TABLE IF NOT EXISTS shared_notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        note_id INTEGER,
        shared_with_user_id INTEGER,
        shared_by_user_id INTEGER,
        can_edit INTEGER DEFAULT 0,
        shared_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE,
        FOREIGN KEY (shared_with_user_id) REFERENCES users(id),
        FOREIGN KEY (shared_by_user_id) REFERENCES users(id)
    )''')
    
    conn.commit()
    conn.close()

# Initialize database
init_db()

# Database helper
def get_db():
    conn = sqlite3.connect('notes.db')
    conn.row_factory = sqlite3.Row
    return conn

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db()
        c = conn.cursor()
        
        # Check if user exists
        c.execute('SELECT * FROM users WHERE email = ?', (email,))
        if c.fetchone():
            flash('Email already registered!', 'error')
            conn.close()
            return redirect(url_for('signup'))
        
        # Create user
        hashed_password = generate_password_hash(password)
        c.execute('INSERT INTO users (name, email, password) VALUES (?, ?, ?)',
                  (name, email, hashed_password))
        conn.commit()
        conn.close()
        
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db()
        c = conn.cursor()
        c.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = c.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['theme'] = user['theme']
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    c = conn.cursor()
    
    # Get user's notes
    c.execute('''SELECT n.*, GROUP_CONCAT(t.tag) as tags, cat.name as category_name
                 FROM notes n
                 LEFT JOIN tags t ON n.id = t.note_id
                 LEFT JOIN categories cat ON n.category_id = cat.id
                 WHERE n.user_id = ? AND n.archived = 0
                 GROUP BY n.id
                 ORDER BY n.pinned DESC, n.updated_at DESC''', (session['user_id'],))
    notes = c.fetchall()
    
    # Get shared notes
    c.execute('''SELECT n.*, u.name as owner_name, GROUP_CONCAT(t.tag) as tags
                 FROM notes n
                 JOIN shared_notes sn ON n.id = sn.note_id
                 JOIN users u ON n.user_id = u.id
                 LEFT JOIN tags t ON n.id = t.note_id
                 WHERE sn.shared_with_user_id = ? AND n.archived = 0
                 GROUP BY n.id''', (session['user_id'],))
    shared_notes = c.fetchall()
    
    # Get categories
    c.execute('SELECT * FROM categories WHERE user_id = ?', (session['user_id'],))
    categories = c.fetchall()
    
    # Get upcoming reminders
    c.execute('''SELECT * FROM notes 
                 WHERE user_id = ? AND reminder IS NOT NULL 
                 AND reminder > datetime('now') 
                 ORDER BY reminder ASC LIMIT 5''', (session['user_id'],))
    reminders = c.fetchall()
    
    conn.close()
    
    return render_template('dashboard.html', 
                         notes=notes, 
                         shared_notes=shared_notes,
                         categories=categories,
                         reminders=reminders)

@app.route('/note/create', methods=['POST'])
@login_required
def create_note():
    title = request.form['title']
    content = request.form['content']
    color = request.form.get('color', '#ffffff')
    category_id = request.form.get('category_id')
    tags = request.form.get('tags', '').split(',')
    reminder = request.form.get('reminder')
    
    conn = get_db()
    c = conn.cursor()
    
    # Insert note
    c.execute('''INSERT INTO notes (user_id, title, content, color, category_id, reminder)
                 VALUES (?, ?, ?, ?, ?, ?)''',
              (session['user_id'], title, content, color, category_id or None, reminder or None))
    note_id = c.lastrowid
    
    # Insert tags
    for tag in tags:
        tag = tag.strip()
        if tag:
            c.execute('INSERT INTO tags (note_id, tag) VALUES (?, ?)', (note_id, tag))
    
    conn.commit()
    conn.close()
    
    flash('Note created successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/note/update/<int:note_id>', methods=['POST'])
@login_required
def update_note(note_id):
    title = request.form['title']
    content = request.form['content']
    color = request.form.get('color', '#ffffff')
    category_id = request.form.get('category_id')
    tags = request.form.get('tags', '').split(',')
    reminder = request.form.get('reminder')
    
    conn = get_db()
    c = conn.cursor()
    
    # Update note
    c.execute('''UPDATE notes 
                 SET title = ?, content = ?, color = ?, category_id = ?, 
                     reminder = ?, updated_at = CURRENT_TIMESTAMP
                 WHERE id = ? AND user_id = ?''',
              (title, content, color, category_id or None, reminder or None, note_id, session['user_id']))
    
    # Delete old tags
    c.execute('DELETE FROM tags WHERE note_id = ?', (note_id,))
    
    # Insert new tags
    for tag in tags:
        tag = tag.strip()
        if tag:
            c.execute('INSERT INTO tags (note_id, tag) VALUES (?, ?)', (note_id, tag))
    
    conn.commit()
    conn.close()
    
    flash('Note updated successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/note/delete/<int:note_id>')
@login_required
def delete_note(note_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('DELETE FROM notes WHERE id = ? AND user_id = ?', (note_id, session['user_id']))
    conn.commit()
    conn.close()
    
    flash('Note deleted successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/note/toggle-pin/<int:note_id>')
@login_required
def toggle_pin(note_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('UPDATE notes SET pinned = NOT pinned WHERE id = ? AND user_id = ?', 
              (note_id, session['user_id']))
    conn.commit()
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/note/toggle-archive/<int:note_id>')
@login_required
def toggle_archive(note_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('UPDATE notes SET archived = NOT archived WHERE id = ? AND user_id = ?', 
              (note_id, session['user_id']))
    conn.commit()
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/archived')
@login_required
def archived_notes():
    conn = get_db()
    c = conn.cursor()
    c.execute('''SELECT n.*, GROUP_CONCAT(t.tag) as tags 
                 FROM notes n
                 LEFT JOIN tags t ON n.id = t.note_id
                 WHERE n.user_id = ? AND n.archived = 1
                 GROUP BY n.id
                 ORDER BY n.updated_at DESC''', (session['user_id'],))
    notes = c.fetchall()
    conn.close()
    return render_template('archived.html', notes=notes)

@app.route('/category/create', methods=['POST'])
@login_required
def create_category():
    name = request.form['name']
    color = request.form.get('color', '#667eea')
    
    conn = get_db()
    c = conn.cursor()
    c.execute('INSERT INTO categories (user_id, name, color) VALUES (?, ?, ?)',
              (session['user_id'], name, color))
    conn.commit()
    conn.close()
    
    flash('Category created!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/share/note/<int:note_id>', methods=['POST'])
@login_required
def share_note(note_id):
    email = request.form['email']
    can_edit = 1 if request.form.get('can_edit') else 0
    
    conn = get_db()
    c = conn.cursor()
    
    # Find user by email
    c.execute('SELECT id FROM users WHERE email = ?', (email,))
    user = c.fetchone()
    
    if not user:
        flash('User not found!', 'error')
        conn.close()
        return redirect(url_for('dashboard'))
    
    # Check if already shared
    c.execute('SELECT * FROM shared_notes WHERE note_id = ? AND shared_with_user_id = ?',
              (note_id, user['id']))
    if c.fetchone():
        flash('Note already shared with this user!', 'error')
        conn.close()
        return redirect(url_for('dashboard'))
    
    # Share note
    c.execute('''INSERT INTO shared_notes (note_id, shared_with_user_id, shared_by_user_id, can_edit)
                 VALUES (?, ?, ?, ?)''', (note_id, user['id'], session['user_id'], can_edit))
    conn.commit()
    conn.close()
    
    flash('Note shared successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/export/note/<int:note_id>/<format>')
@login_required
def export_note(note_id, format):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM notes WHERE id = ? AND user_id = ?', (note_id, session['user_id']))
    note = c.fetchone()
    conn.close()
    
    if not note:
        flash('Note not found!', 'error')
        return redirect(url_for('dashboard'))
    
    if format == 'txt':
        output = f"{note['title']}\n\n{note['content']}"
        return send_file(
            io.BytesIO(output.encode()),
            mimetype='text/plain',
            as_attachment=True,
            download_name=f"{note['title']}.txt"
        )
    
    elif format == 'pdf':
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title = Paragraph(note['title'], styles['Heading1'])
        story.append(title)
        story.append(Spacer(1, 0.2*inch))
        
        # Content
        content = Paragraph(note['content'].replace('\n', '<br/>'), styles['BodyText'])
        story.append(content)
        
        doc.build(story)
        buffer.seek(0)
        
        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"{note['title']}.pdf"
        )

@app.route('/search')
@login_required
def search():
    query = request.args.get('q', '')
    
    conn = get_db()
    c = conn.cursor()
    c.execute('''SELECT n.*, GROUP_CONCAT(t.tag) as tags 
                 FROM notes n
                 LEFT JOIN tags t ON n.id = t.note_id
                 WHERE n.user_id = ? AND (n.title LIKE ? OR n.content LIKE ?)
                 GROUP BY n.id''', (session['user_id'], f'%{query}%', f'%{query}%'))
    notes = c.fetchall()
    conn.close()
    
    return render_template('search.html', notes=notes, query=query)

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        theme = request.form.get('theme', 'light')
        
        conn = get_db()
        c = conn.cursor()
        c.execute('UPDATE users SET theme = ? WHERE id = ?', (theme, session['user_id']))
        conn.commit()
        conn.close()
        
        session['theme'] = theme
        flash('Settings updated!', 'success')
        return redirect(url_for('settings'))
    
    return render_template('settings.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
