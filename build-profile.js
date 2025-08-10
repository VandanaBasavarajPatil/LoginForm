document.getElementById('buildProfileForm').addEventListener('submit', async function(e) {
    e.preventDefault();
  
    // Capture the form data
    const fullName = document.getElementById('fullName').value.trim();
    const emailAddress = document.getElementById('emailAddress').value.trim();
    const experienceLevel = document.getElementById('experienceLevel').value;
    const skills = document.getElementById('skills').value.trim();
    const educationBackground = document.getElementById('educationBackground').value.trim();
    const careerInterests = document.getElementById('careerInterests').value.trim();
  
    // Validate input
    if (!fullName || !emailAddress || !experienceLevel || !skills || !educationBackground || !careerInterests) {
      alert('Please fill in all fields!');
      return;
    }

    const profileData = {
      fullName: fullName,
      emailAddress: emailAddress,
      experienceLevel: experienceLevel,
      skills: skills.split('\n').filter(skill => skill.trim().length > 0),
      educationBackground: educationBackground,
      careerInterests: careerInterests
    };
  
    console.log('Profile Data:', profileData);
    
    try {
      // Check if user is logged in
      const authToken = localStorage.getItem('authToken');
      if (!authToken) {
        alert('Please login first!');
        window.location.href = 'index.html';
        return;
      }

      // Send profile data to backend
      const response = await fetch('/profile', {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify(profileData)
      });

      const result = await response.json();
      
      if (response.ok) {
        // Persist latest user for adaptive quiz
        if (result && result.user) {
          localStorage.setItem('userData', JSON.stringify(result.user));
        }
        alert('Profile updated successfully!');
        // Redirect to quiz page next (no resume page anymore)
        window.location.href = 'quiz.html';
      } else {
        // Show error message from backend
        alert(result.message || 'Profile update failed!');
      }
    } catch (error) {
      console.error('Profile update error:', error);
      alert('Profile update failed! Please try again.');
    }
    
    // Clear form after submission
    this.reset();
  });

