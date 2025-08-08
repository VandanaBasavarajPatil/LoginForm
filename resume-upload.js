// Resume Upload Functionality
document.addEventListener('DOMContentLoaded', function() {
  const uploadArea = document.getElementById('uploadArea');
  const fileInput = document.getElementById('resumeFile');
  const fileInfo = document.getElementById('fileInfo');
  const fileName = document.getElementById('fileName');
  const fileSize = document.getElementById('fileSize');
  const removeFile = document.getElementById('removeFile');
  const uploadBtn = document.querySelector('.upload-btn');
  const extractedSkills = document.getElementById('extractedSkills');
  const skillsContainer = document.getElementById('skillsContainer');
  const addToProfileBtn = document.getElementById('addToProfile');

  let selectedFile = null;
  let extractedSkillsList = [];

  // Check if user is logged in
  const authToken = localStorage.getItem('authToken');
  if (!authToken) {
    alert('Please login first!');
    window.location.href = 'index.html';
    return;
  }

  // Drag and drop functionality
  uploadArea.addEventListener('dragover', function(e) {
    e.preventDefault();
    uploadArea.classList.add('dragover');
  });

  uploadArea.addEventListener('dragleave', function(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
  });

  uploadArea.addEventListener('drop', function(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFile(files[0]);
    }
  });

  // Click to upload
  uploadArea.addEventListener('click', function() {
    fileInput.click();
  });

  fileInput.addEventListener('change', function(e) {
    if (e.target.files.length > 0) {
      handleFile(e.target.files[0]);
    }
  });

  // Handle file selection
  function handleFile(file) {
    if (file.type !== 'application/pdf') {
      alert('Please upload a PDF file only.');
      return;
    }

    if (file.size > 5 * 1024 * 1024) { // 5MB limit
      alert('File size must be less than 5MB.');
      return;
    }

    selectedFile = file;
    displayFileInfo(file);
    uploadBtn.disabled = false;
  }

  // Display file information
  function displayFileInfo(file) {
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    fileInfo.style.display = 'flex';
    uploadArea.style.display = 'none';
  }

  // Format file size
  function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }

  // Remove file
  removeFile.addEventListener('click', function() {
    selectedFile = null;
    fileInfo.style.display = 'none';
    uploadArea.style.display = 'block';
    uploadBtn.disabled = true;
    extractedSkills.style.display = 'none';
    extractedSkillsList = [];
    fileInput.value = '';
  });

  // Process resume and extract skills
  document.getElementById('resumeForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    if (!selectedFile) {
      alert('Please select a PDF file first.');
      return;
    }

    // Show loading state
    uploadBtn.textContent = 'Processing...';
    uploadBtn.disabled = true;

    try {
      // Send resume to backend for processing
      const formData = new FormData();
      formData.append('resume', selectedFile);

      const response = await fetch('/upload-resume', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${authToken}`
        },
        body: formData
      });

      const result = await response.json();
      
      if (response.ok) {
        extractedSkillsList = result.extractedSkills || [];
        displayExtractedSkills();
      } else {
        alert(result.message || 'Error processing resume. Please try again.');
      }
      
    } catch (error) {
      console.error('Error processing resume:', error);
      alert('Error processing resume. Please try again.');
    } finally {
      uploadBtn.textContent = 'Process Resume';
      uploadBtn.disabled = false;
    }
  });

  // Display extracted skills
  function displayExtractedSkills() {
    skillsContainer.innerHTML = '';
    
    extractedSkillsList.forEach(skill => {
      const skillTag = document.createElement('div');
      skillTag.className = 'skill-tag';
      skillTag.textContent = skill;
      skillTag.addEventListener('click', function() {
        this.classList.toggle('selected');
      });
      skillsContainer.appendChild(skillTag);
    });
    
    extractedSkills.style.display = 'block';
  }

  // Add selected skills to profile
  addToProfileBtn.addEventListener('click', async function() {
    const selectedSkills = Array.from(document.querySelectorAll('.skill-tag.selected'))
      .map(tag => tag.textContent);
    
    if (selectedSkills.length === 0) {
      alert('Please select at least one skill to add to your profile.');
      return;
    }

    try {
      // Send selected skills to backend
      const response = await fetch('/add-resume-skills', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify({
          skills: selectedSkills
        })
      });

      const result = await response.json();
      
      if (response.ok) {
        alert(`Added ${selectedSkills.length} skills to your profile!`);
        // Continue to next step (you can create skill-analysis.html or redirect elsewhere)
        window.location.href = 'profile.html';
      } else {
        alert(result.message || 'Error adding skills to profile.');
      }
      
    } catch (error) {
      console.error('Error adding skills:', error);
      alert('Error adding skills to profile. Please try again.');
    }
  });
}); 