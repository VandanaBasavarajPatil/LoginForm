from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
import os
from functools import wraps

app = Flask(__name__)
CORS(app)

# Configuration
app.config['SECRET_KEY'] = 'your-super-secret-jwt-key-change-this-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:vandanapatil%4056@localhost/skill_gap_db'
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
    career_goal = db.Column(db.String(200), nullable=False)
    skills = db.Column(db.Text)  # JSON string of skills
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
        if not all(key in data for key in ['name', 'email', 'password', 'careerGoal', 'skills']):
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
            career_goal=data['careerGoal'],
            skills=data['skills'] if isinstance(data['skills'], str) else ','.join(data['skills'])
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        # Generate token
        token = jwt.encode({
            'user_id': new_user.id,
            'email': new_user.email,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, app.config['SECRET_KEY'])
        
        return jsonify({
            'message': 'User registered successfully',
            'token': token,
            'user': {
                'id': new_user.id,
                'name': new_user.name,
                'email': new_user.email,
                'careerGoal': new_user.career_goal,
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
        }, app.config['SECRET_KEY'])
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'careerGoal': user.career_goal,
                'skills': user.skills.split(',') if user.skills else []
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
            'careerGoal': current_user.career_goal,
            'skills': current_user.skills.split(',') if current_user.skills else [],
            'resumeSkills': current_user.resume_skills.split(',') if current_user.resume_skills else []
        })
        
    except Exception as e:
        return jsonify({'message': 'Server error', 'error': str(e)}), 500

@app.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    try:
        data = request.get_json()
        
        if 'name' in data:
            current_user.name = data['name']
        if 'careerGoal' in data:
            current_user.career_goal = data['careerGoal']
        if 'skills' in data:
            current_user.skills = data['skills'] if isinstance(data['skills'], str) else ','.join(data['skills'])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': {
                'id': current_user.id,
                'name': current_user.name,
                'email': current_user.email,
                'careerGoal': current_user.career_goal,
                'skills': current_user.skills.split(',') if current_user.skills else []
            }
        })
        
    except Exception as e:
        return jsonify({'message': 'Server error', 'error': str(e)}), 500

@app.route('/upload-resume', methods=['POST'])
@token_required
def upload_resume(current_user):
    try:
        # Check if file was uploaded
        if 'resume' not in request.files:
            return jsonify({'message': 'No file uploaded'}), 400
        
        file = request.files['resume']
        
        # Check if file is valid
        if file.filename == '':
            return jsonify({'message': 'No file selected'}), 400
        
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'message': 'Only PDF files are allowed'}), 400
        
        # Mock skill extraction (in real app, this would use AI/ML)
        # For now, we'll return some common skills based on the filename
        extracted_skills = ['JavaScript', 'React', 'Node.js', 'Python', 'MongoDB', 'Express.js', 'HTML5', 'CSS3']
        
        return jsonify({
            'message': 'Resume uploaded and processed successfully',
            'extractedSkills': extracted_skills
        })
        
    except Exception as e:
        return jsonify({'message': 'Server error', 'error': str(e)}), 500

@app.route('/add-resume-skills', methods=['POST'])
@token_required
def add_resume_skills(current_user):
    try:
        data = request.get_json()
        
        if 'skills' not in data:
            return jsonify({'message': 'Skills are required'}), 400
        
        # Update user's resume skills
        current_user.resume_skills = data['skills'] if isinstance(data['skills'], str) else ','.join(data['skills'])
        db.session.commit()
        
        return jsonify({
            'message': 'Resume skills added successfully',
            'resumeSkills': current_user.resume_skills.split(',') if current_user.resume_skills else []
        })
        
    except Exception as e:
        return jsonify({'message': 'Server error', 'error': str(e)}), 500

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
    app.run(debug=True, host='0.0.0.0', port=5000)