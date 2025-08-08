document.getElementById('loginForm').addEventListener('submit', async function(e) {
    e.preventDefault();
  
    // Capture the form data
    const name = document.getElementById('name').value.trim();
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value.trim();
    const careerGoal = document.getElementById('career-goal').value.trim();
    const skills = document.getElementById('skills').value.trim();
  
    // Validate input
    if (!name || !email || !password || !careerGoal || !skills) {
      alert('Please fill in all fields!');
      return;
    }

    const userProfile = {
      name: name,
      email: email,
      password: password,
      careerGoal: careerGoal,
      skills: skills.split(',').map(skill => skill.trim())
    };
  
    console.log('User Profile:', userProfile);
    
    try {
      // Send registration request to backend
      const response = await fetch('/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userProfile)
      });

      const result = await response.json();
      
      if (response.ok) {
        // Store the token for future requests
        localStorage.setItem('authToken', result.token);
        localStorage.setItem('userData', JSON.stringify(result.user));
        
        alert('Profile created successfully! You can now login with your email and password.');
        // Redirect to login page
        window.location.href = 'index.html';
      } else {
        // Show error message from backend
        alert(result.message || 'Profile creation failed!');
      }
    } catch (error) {
      console.error('Registration error:', error);
      alert('Profile creation failed! Please try again.');
    }
    
    // Clear form after submission
    this.reset();
  });
  