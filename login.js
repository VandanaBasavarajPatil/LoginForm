document.getElementById('loginForm').addEventListener('submit', async function(e) {
    e.preventDefault();
  
    // Capture the login form data
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value.trim();
  
    // Validate input
    if (!email || !password) {
      alert('Please fill in all fields!');
      return;
    }

    const loginData = {
      email: email,
      password: password
    };
  
    console.log('Login Data:', loginData);
    
    try {
      // Send login request to backend
      const response = await fetch('/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(loginData)
      });

      const result = await response.json();
      
      if (response.ok) {
        // Store the token for future requests
        localStorage.setItem('authToken', result.token);
        localStorage.setItem('userData', JSON.stringify(result.user));
        
        // Always go to Build Profile after login per requirements
        alert('Login successful! Please complete your profile.');
        window.location.href = 'build-profile.html';
      } else {
        // Show error message from backend
        alert(result.message || 'Login failed!');
      }
    } catch (error) {
      console.error('Login error:', error);
      alert('Login failed! Please try again.');
    }
    
    // Clear form after submission
    this.reset();
  });
  
  // Forgot password functionality (placeholder)
  document.querySelector('.forgot-password .link').addEventListener('click', function(e) {
    e.preventDefault();
    alert('Forgot password functionality will be implemented here.');
  }); 