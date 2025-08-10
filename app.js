document.getElementById('loginForm').addEventListener('submit', async function(e) {
    e.preventDefault();
  
    // Capture the form data
    const name = document.getElementById('name').value.trim();
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value.trim();
    const confirmPassword = document.getElementById('confirm-password').value.trim();
  
    // Validate input
    if (!name || !email || !password || !confirmPassword) {
      alert('Please fill in all fields!');
      return;
    }

    // Check if passwords match
    if (password !== confirmPassword) {
      alert('Passwords do not match!');
      return;
    }

    const userProfile = {
      name: name,
      email: email,
      password: password,
      skills: []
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
        
        alert('Account created successfully! Please complete your profile.');
        // Redirect to build profile page
        window.location.href = 'build-profile.html';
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
  