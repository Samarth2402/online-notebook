# NotesKeeper - Advanced Note-Taking Web Application

A feature-rich note-taking web application built with Python Flask, SQLite, and modern web technologies.

## 🌟 Features

### Core Features
✅ **User Authentication** - Secure signup, login, and logout
✅ **Note Management** - Create, edit, delete notes with rich text editor
✅ **Pin Important Notes** - Keep critical notes at the top
✅ **Color-Coded Notes** - 8 beautiful colors to organize visually
✅ **Search Functionality** - Find notes by title, content, or tags
✅ **Archive System** - Hide old notes without deleting them
✅ **Tags/Labels** - Organize notes with multiple tags

### Advanced Features
🎨 **Rich Text Editor** - Bold, italic, underline, lists, and headings
📁 **Categories/Folders** - Organize notes in custom categories
🌙 **Dark Mode** - Easy on the eyes theme switching
📤 **Export Notes** - Download notes as PDF or TXT files
🔔 **Reminders** - Set datetime reminders for important notes
👥 **Share Notes** - Share notes with other users (view or edit permissions)

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Setup Steps

1. **Clone or download the project files**

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
python app.py
```

4. **Access the application**
Open your browser and go to: `http://localhost:5000`

## 📁 Project Structure

```
notes-app/
│
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── notes.db              # SQLite database (auto-created)
│
├── templates/            # HTML templates
│   ├── base.html        # Base template with dark mode
│   ├── login.html       # Login page
│   ├── signup.html      # Signup page
│   ├── dashboard.html   # Main dashboard
│   ├── archived.html    # Archived notes page
│   ├── settings.html    # Settings page
│   └── search.html      # Search results page
│
└── static/
    └── uploads/          # User uploaded files (auto-created)
```

## 💡 Usage Guide

### Getting Started
1. **Sign Up** - Create a new account with name, email, and password
2. **Login** - Access your account
3. **Create Note** - Click "New Note" button
4. **Use Rich Text Editor** - Format your notes with bold, italic, lists, etc.
5. **Add Categories** - Organize notes into folders
6. **Set Reminders** - Never forget important tasks
7. **Share Notes** - Collaborate with other users

### Keyboard Shortcuts (in Rich Text Editor)
- **Ctrl+B** - Bold
- **Ctrl+I** - Italic
- **Ctrl+U** - Underline

### Features Walkthrough

#### 1. Creating Notes
- Click "New Note" button
- Add a title and content using the rich text editor
- Choose a color, category, and tags
- Set a reminder (optional)
- Click "Save Note"

#### 2. Organizing Notes
- **Pin Notes**: Click the pin icon to keep notes at the top
- **Categories**: Create folders to group related notes
- **Tags**: Add multiple tags for easy filtering
- **Colors**: Use 8 different colors for visual organization

#### 3. Sharing Notes
- Click "Share" button on any note
- Enter the recipient's email
- Choose if they can edit or only view
- Click "Share"

#### 4. Exporting Notes
- Click "Export" button on any note
- Choose PDF or TXT format
- File downloads automatically

#### 5. Dark Mode
- Go to Settings
- Select "Dark Mode"
- Theme applies immediately

#### 6. Search
- Use the search bar at the top
- Search by title, content, or tags
- Results appear instantly

## 🛠️ Technical Details

### Database Schema

**Users Table**
- id, name, email, password (hashed), theme, created_at

**Notes Table**
- id, user_id, category_id, title, content, color, pinned, archived, reminder, created_at, updated_at

**Categories Table**
- id, user_id, name, color, created_at

**Tags Table**
- id, note_id, tag

**Shared Notes Table**
- id, note_id, shared_with_user_id, shared_by_user_id, can_edit, shared_at

### Security Features
- Password hashing with Werkzeug
- Session-based authentication
- SQL injection prevention with parameterized queries
- CSRF protection (Flask built-in)

## 🎨 Customization

### Changing Colors
Edit the color options in `templates/dashboard.html` around line 350

### Adding More Categories
Users can create unlimited categories from the dashboard

### Modifying Rich Text Editor
Edit the toolbar buttons in `templates/dashboard.html` around line 320

## 📝 Future Enhancements

Potential features to add:
- [ ] Email notifications for reminders
- [ ] Image attachments in notes
- [ ] Note templates
- [ ] Bulk operations (delete, archive multiple)
- [ ] Import notes from other apps
- [ ] Mobile app (React Native/Flutter)
- [ ] API for third-party integrations
- [ ] Two-factor authentication
- [ ] Note versioning/history
- [ ] Collaborative real-time editing

## 🐛 Troubleshooting

**Database errors?**
- Delete `notes.db` file and restart the app (will reset all data)

**Port already in use?**
- Change port in `app.py`: `app.run(debug=True, port=5001)`

**CSS not loading?**
- Clear browser cache or hard refresh (Ctrl+Shift+R)

## 📄 License

This project is open source and available for educational purposes.

## 👨‍💻 Developer Notes

- Built with Flask (Python web framework)
- SQLite for database (no setup required)
- Vanilla JavaScript (no frameworks needed)
- CSS with CSS Variables for theming
- Responsive design for mobile/tablet/desktop

## 🙏 Credits

- Font Awesome for icons
- Google Fonts for Inter font
- ReportLab for PDF generation

---

**Happy Note-Taking! 📝✨**

For questions or issues, please create an issue in the repository.
