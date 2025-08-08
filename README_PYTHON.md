# Skill Gap Analysis Backend (Python/Flask)

A Flask backend for the Skill Gap Analysis System with MySQL database.

## Features

- **User Authentication** - Login/Register with JWT tokens
- **Profile Management** - Create and update user profiles
- **Resume Upload** - PDF upload with skill extraction simulation
- **Job Roles** - Pre-defined job roles with required skills
- **Skill Gap Analysis** - Compare user skills with job requirements
- **MySQL Database** - Relational database with SQLAlchemy ORM

## Prerequisites

- Python 3.8 or higher
- MySQL Server
- pip (Python package manager)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd skill-gap-analysis-backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up MySQL**
   - Install MySQL Server
   - Create a MySQL user or use root
   - Update database connection in `app.py` if needed

5. **Set up the database**
   ```bash
   python setup_database.py
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

## Database Configuration

Update the database connection in `app.py`:

```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://username:password@localhost/skill_gap_db'
```

Replace `username` and `password` with your MySQL credentials.

## API Endpoints

### Authentication
- `POST /api/register` - Register new user
- `POST /api/login` - User login

### Profile Management
- `GET /api/profile` - Get user profile (protected)
- `PUT /api/profile` - Update user profile (protected)

### Resume Upload
- `POST /api/upload-resume` - Upload PDF resume (protected)
- `POST /api/add-resume-skills` - Add extracted skills to profile (protected)

### Job Roles
- `GET /api/job-roles` - Get all job roles

### Database Management
- `POST /api/seed-data` - Seed database with job roles

### Health Check
- `GET /api/health` - Server health check

## Database Schema

### User Table
```sql
CREATE TABLE user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    career_goal VARCHAR(200) NOT NULL,
    skills TEXT,
    resume_skills TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Job Role Table
```sql
CREATE TABLE job_role (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    required_skills TEXT,
    category VARCHAR(50) NOT NULL
);
```

## File Structure

```
backend/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── setup_database.py     # Database setup script
├── README_PYTHON.md     # This file
└── uploads/             # File upload directory (if needed)
```

## Security Features

- **Password Hashing** - Using Werkzeug security
- **JWT Authentication** - Secure token-based auth
- **Input Validation** - Request data validation
- **CORS** - Cross-origin resource sharing enabled
- **SQL Injection Protection** - Using SQLAlchemy ORM

## Development

### Running in Development Mode
```bash
python app.py
```

### Database Setup
```bash
python setup_database.py
```

### Seeding Database
```bash
curl -X POST http://localhost:5000/api/seed-data
```

## API Usage Examples

### Register User
```javascript
fetch('/api/register', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    name: 'John Doe',
    email: 'john@example.com',
    password: 'password123',
    careerGoal: 'Full Stack Developer',
    skills: ['JavaScript', 'React', 'Node.js']
  })
});
```

### Login
```javascript
fetch('/api/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'john@example.com',
    password: 'password123'
  })
});
```

### Upload Resume (Simulated)
```javascript
fetch('/api/upload-resume', {
  method: 'POST',
  headers: { 
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({})
});
```

### Add Resume Skills
```javascript
fetch('/api/add-resume-skills', {
  method: 'POST',
  headers: { 
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    skills: ['JavaScript', 'React', 'Node.js']
  })
});
```

## Error Handling

The API returns consistent error responses:

```json
{
  "message": "Error description",
  "error": "Detailed error message"
}
```

## Production Deployment

1. **Set production environment variables**
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=your-production-secret-key
   ```

2. **Install production dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Use a production WSGI server**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

## Troubleshooting

### Common Issues

1. **MySQL Connection Error**
   - Ensure MySQL server is running
   - Check database credentials in `app.py`
   - Verify database exists: `python setup_database.py`

2. **Import Errors**
   - Activate virtual environment
   - Install dependencies: `pip install -r requirements.txt`

3. **Port Already in Use**
   - Change port in `app.py`: `app.run(port=5001)`
   - Or kill existing process on port 5000

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details 