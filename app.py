from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
import os
from functools import wraps
from sqlalchemy import text

app = Flask(__name__)
CORS(app)

# Configuration
app.config['SECRET_KEY'] = 'your-super-secret-jwt-key-change-this-in-production'
# Ensure instance dir exists and use absolute SQLite path
project_root = os.path.dirname(os.path.abspath(__file__))
sqlite_db_path = os.path.join(project_root, 'instance', 'skill_gap.db')
os.makedirs(os.path.dirname(sqlite_db_path), exist_ok=True)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{sqlite_db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Serve static files
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    # Keep career_goal for compatibility with existing DB schema
    career_goal = db.Column(db.String(200), nullable=False, default='')
    experience_level = db.Column(db.String(50), nullable=True)
    skills = db.Column(db.Text)  # JSON string of skills
    education_background = db.Column(db.Text)  # Educational background
    career_interests = db.Column(db.Text)  # Career interests
    resume_skills = db.Column(db.Text)  # JSON string of resume skills
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class JobRole(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    required_skills = db.Column(db.Text)  # JSON string of skills
    category = db.Column(db.String(50), nullable=False)

# JWT Token decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].split(" ")[1]
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user = User.query.filter_by(id=data['user_id']).first()
        except:
            return jsonify({'message': 'Token is invalid!'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

# Routes

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'message': 'Server is running',
        'timestamp': datetime.datetime.utcnow().isoformat()
    })

@app.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        # Validation
        if not all(key in data for key in ['name', 'email', 'password']):
            return jsonify({'message': 'Missing required fields'}), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user:
            return jsonify({'message': 'User with this email already exists'}), 400
        
        # Create new user
        hashed_password = generate_password_hash(data['password'])
        new_user = User(
            name=data['name'],
            email=data['email'],
            password=hashed_password,
            career_goal='',  # Set empty string for career goal since it's removed
            skills=data.get('skills', '') if isinstance(data.get('skills', ''), str) else ','.join(data.get('skills', []))
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        # Generate token
        token = jwt.encode({
            'user_id': new_user.id,
            'email': new_user.email,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, app.config['SECRET_KEY'], algorithm="HS256")
        
        return jsonify({
            'message': 'User registered successfully',
            'token': token,
            'user': {
                'id': new_user.id,
                'name': new_user.name,
                'email': new_user.email,
                'skills': new_user.skills.split(',') if new_user.skills else []
            }
        }), 201
        
    except Exception as e:
        return jsonify({'message': 'Server error', 'error': str(e)}), 500

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not all(key in data for key in ['email', 'password']):
            return jsonify({'message': 'Email and password are required'}), 400
        
        user = User.query.filter_by(email=data['email']).first()
        
        if not user or not check_password_hash(user.password, data['password']):
            return jsonify({'message': 'Invalid email or password'}), 401
        
        # Generate token
        token = jwt.encode({
            'user_id': user.id,
            'email': user.email,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, app.config['SECRET_KEY'], algorithm="HS256")
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'experienceLevel': user.experience_level or '',
                'skills': user.skills.split(',') if user.skills else [],
                'educationBackground': user.education_background or '',
                'careerInterests': user.career_interests or ''
            }
        })
        
    except Exception as e:
        return jsonify({'message': 'Server error', 'error': str(e)}), 500

@app.route('/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    try:
        return jsonify({
            'id': current_user.id,
            'name': current_user.name,
            'email': current_user.email,
            'experienceLevel': current_user.experience_level or '',
            'skills': current_user.skills.split(',') if current_user.skills else [],
            'educationBackground': current_user.education_background or '',
            'careerInterests': current_user.career_interests or '',
            'resumeSkills': current_user.resume_skills.split(',') if current_user.resume_skills else []
        })
        
    except Exception as e:
        return jsonify({'message': 'Server error', 'error': str(e)}), 500

@app.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    try:
        data = request.get_json()
        
        if 'fullName' in data:
            current_user.name = data['fullName']
        if 'emailAddress' in data:
            current_user.email = data['emailAddress']
        if 'experienceLevel' in data:
            current_user.experience_level = data['experienceLevel']
        if 'skills' in data:
            current_user.skills = data['skills'] if isinstance(data['skills'], str) else ','.join(data['skills'])
        if 'educationBackground' in data:
            current_user.education_background = data['educationBackground']
        if 'careerInterests' in data:
            current_user.career_interests = data['careerInterests']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': {
                'id': current_user.id,
                'name': current_user.name,
                'email': current_user.email,
                'experienceLevel': current_user.experience_level or '',
                'skills': current_user.skills.split(',') if current_user.skills else [],
                'educationBackground': current_user.education_background or '',
                'careerInterests': current_user.career_interests or ''
            }
        })
        
    except Exception as e:
        return jsonify({'message': 'Server error', 'error': str(e)}), 500

@app.route('/upload-resume', methods=['POST'])
def deprecated_upload_resume():
    return jsonify({'message': 'Endpoint removed'}), 410

@app.route('/add-resume-skills', methods=['POST'])
def deprecated_add_resume_skills():
    return jsonify({'message': 'Endpoint removed'}), 410

@app.route('/job-roles', methods=['GET'])
def get_job_roles():
    try:
        job_roles = JobRole.query.all()
        roles = []
        
        for role in job_roles:
            roles.append({
                'id': role.id,
                'title': role.title,
                'description': role.description,
                'requiredSkills': role.required_skills.split(',') if role.required_skills else [],
                'category': role.category
            })
        
        return jsonify(roles)
        
    except Exception as e:
        return jsonify({'message': 'Server error', 'error': str(e)}), 500

# Database seeding route
@app.route('/seed-data', methods=['POST'])
def seed_data():
    try:
        # Sample job roles data
        job_roles_data = [
            {
                'title': 'Frontend Developer',
                'description': 'Build user-facing web applications using modern JavaScript frameworks',
                'category': 'Web Development',
                'required_skills': 'HTML5,CSS3,JavaScript,React,Vue.js,Angular,TypeScript,Webpack,Git,Responsive Design,REST API'
            },
            {
                'title': 'Backend Developer',
                'description': 'Develop server-side logic and APIs for web applications',
                'category': 'Web Development',
                'required_skills': 'Node.js,Python,Java,C#,Express.js,Django,Spring Boot,.NET,SQL,MongoDB,PostgreSQL,REST API'
            },
            {
                'title': 'Full Stack Developer',
                'description': 'Develop both frontend and backend components of web applications',
                'category': 'Web Development',
                'required_skills': 'HTML5,CSS3,JavaScript,React,Node.js,Express.js,SQL,MongoDB,Git,REST API,TypeScript,Docker'
            },
            {
                'title': 'Data Scientist',
                'description': 'Analyze complex data sets to help organizations make better decisions',
                'category': 'Data Science',
                'required_skills': 'Python,R,SQL,Machine Learning,Statistics,Pandas,NumPy,Scikit-learn,TensorFlow,PyTorch,Jupyter'
            },
            {
                'title': 'DevOps Engineer',
                'description': 'Manage infrastructure and deployment processes for software applications',
                'category': 'DevOps',
                'required_skills': 'Docker,Kubernetes,AWS,Azure,Linux,Git,Jenkins,CI/CD,Terraform,Ansible,Monitoring'
            },
            {
                'title': 'Mobile Developer',
                'description': 'Develop applications for iOS and Android platforms',
                'category': 'Mobile Development',
                'required_skills': 'Swift,Kotlin,React Native,Flutter,Xcode,Android Studio,REST API,Git,Firebase,App Store,Google Play'
            },
            {
                'title': 'UI/UX Designer',
                'description': 'Design user interfaces and create user experience flows',
                'category': 'Design',
                'required_skills': 'Figma,Adobe XD,Sketch,Photoshop,Illustrator,User Research,Wireframing,Prototyping,Design Systems'
            },
            {
                'title': 'Product Manager',
                'description': 'Lead product development and manage product lifecycle',
                'category': 'Product Management',
                'required_skills': 'Product Strategy,User Research,Agile,Scrum,JIRA,Analytics,A/B Testing,Roadmapping,Stakeholder Management'
            }
        ]
        
        # Clear existing data
        JobRole.query.delete()
        db.session.commit()
        
        # Insert new data
        for role_data in job_roles_data:
            new_role = JobRole(**role_data)
            db.session.add(new_role)
        
        db.session.commit()
        
        return jsonify({'message': 'Database seeded successfully'})
        
    except Exception as e:
        return jsonify({'message': 'Error seeding database', 'error': str(e)}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Ensure table has all expected columns for both SQLite and MySQL
        try:
            engine_name = db.engine.name
            with db.engine.connect() as connection:
                if engine_name == 'sqlite':
                    pragma_rows = connection.execute(text('PRAGMA table_info(`user`)')).fetchall()
                    columns = [row[1] for row in pragma_rows]
                    if 'career_goal' not in columns:
                        connection.execute(text('ALTER TABLE `user` ADD COLUMN career_goal TEXT NOT NULL DEFAULT ""'))
                    if 'experience_level' not in columns:
                        connection.execute(text('ALTER TABLE `user` ADD COLUMN experience_level TEXT NULL'))
                    if 'education_background' not in columns:
                        connection.execute(text('ALTER TABLE `user` ADD COLUMN education_background TEXT NULL'))
                    if 'career_interests' not in columns:
                        connection.execute(text('ALTER TABLE `user` ADD COLUMN career_interests TEXT NULL'))
                    if 'resume_skills' not in columns:
                        connection.execute(text('ALTER TABLE `user` ADD COLUMN resume_skills TEXT NULL'))
                else:
                    columns = [row[0] for row in connection.execute(text('SHOW COLUMNS FROM `user`')).fetchall()]
                    alter_statements = []
                    if 'career_goal' not in columns:
                        alter_statements.append('ADD COLUMN career_goal VARCHAR(200) NOT NULL DEFAULT ""')
                    if 'experience_level' not in columns:
                        alter_statements.append('ADD COLUMN experience_level VARCHAR(50) NULL')
                    if 'education_background' not in columns:
                        alter_statements.append('ADD COLUMN education_background TEXT NULL')
                    if 'career_interests' not in columns:
                        alter_statements.append('ADD COLUMN career_interests TEXT NULL')
                    if 'resume_skills' not in columns:
                        alter_statements.append('ADD COLUMN resume_skills TEXT NULL')
                    if alter_statements:
                        connection.execute(text(f'ALTER TABLE `user` {", ".join(alter_statements)}'))
        except Exception as e:
            # Log but do not crash app on migration attempt failure
            print(f"Schema ensure warning: {e}")
    app.run(debug=True, host='0.0.0.0', port=5000)