document.addEventListener('DOMContentLoaded', function() {
    const modal = document.getElementById('uploadModal');
    const uploadBtn = document.getElementById('uploadBtn');
    const closeModalBtn = document.getElementById('closeModalBtn');
    const cancelBtn = document.getElementById('cancelBtn');
    const uploadForm = document.getElementById('uploadForm');
    
    // Open modal
    uploadBtn.addEventListener('click', function() {
        modal.classList.add('show');
        document.body.style.overflow = 'hidden';
        
        const backdrop = document.createElement('div');
        backdrop.className = 'modal-backdrop fade show';
        backdrop.id = 'modal-backdrop';
        document.body.appendChild(backdrop);
        
        backdrop.addEventListener('click', closeModal);
    });
    
    // Close modal functions
    function closeModal() {
        modal.classList.remove('show');
        document.body.style.overflow = '';
        
        const backdrop = document.getElementById('modal-backdrop');
        if (backdrop) {
            backdrop.remove();
        }
        
        uploadForm.reset();
        document.getElementById('uploadStatus').innerHTML = '';
    }
    
    closeModalBtn.addEventListener('click', closeModal);
    cancelBtn.addEventListener('click', closeModal);
    
    // Handle form submission
    uploadForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const fileInput = document.getElementById('syllabusFile');
        if (!fileInput.files[0]) {
            alert('Please select a file');
            return;
        }
        
        const formData = new FormData();
        formData.append('file', fileInput.files[0]);
        
        const statusDiv = document.getElementById('uploadStatus');
        const submitBtn = uploadForm.querySelector('button[type="submit"]');
        
        statusDiv.innerHTML = '<div class="alert alert-info mb-0">📤 Uploading and parsing...</div>';
        submitBtn.disabled = true;
        
        fetch(`/courses/${courseId}/upload-syllabus`, {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                statusDiv.innerHTML = `<div class="alert alert-success mb-0">✓ Successfully extracted ${data.deadlines_extracted} deadlines!</div>`;
                setTimeout(() => {
                    closeModal();
                    location.reload();
                }, 1500);
            } else {
                statusDiv.innerHTML = `<div class="alert alert-danger mb-0">✗ Error: ${data.error}</div>`;
                submitBtn.disabled = false;
            }
        })
        .catch(error => {
            console.error('Upload error:', error);
            statusDiv.innerHTML = `<div class="alert alert-danger mb-0">✗ Error: ${error.message}</div>`;
            submitBtn.disabled = false;
        });
    });
    
    // Close on Escape key
    document.addEventListener('keydown', function(event) {
        if (event.key === 'Escape' && modal.classList.contains('show')) {
            closeModal();
        }
    });
});
