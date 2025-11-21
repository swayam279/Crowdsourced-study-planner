const socket = io();
let currentCourseId = null;
let currentTopic = null;
let isStudying = false;

// ✅ FIX: Get User ID from the HTML template to bypass session issues
const appData = document.getElementById('app-data');
const currentUserId = appData ? appData.getAttribute('data-user-id') : null;

document.addEventListener('DOMContentLoaded', function() {
    const studyModal = document.getElementById('studyModal');
    const startStudyingBtn = document.getElementById('startStudyingBtn');
    const leaveStudyBtn = document.getElementById('leaveStudyBtn');
    const closeStudyBtn = document.getElementById('closeStudyBtn');
    const studyNowBtns = document.querySelectorAll('.study-now-btn');
    const studyTopic = document.getElementById('studyTopic');
    // --- CHAT FUNCTIONALITY ---
    const chatInput = document.getElementById('chatInput');
    const sendChatBtn = document.getElementById('sendChatBtn');
    const chatContainer = document.getElementById('chatContainer');

    // 1. Send Message
    function sendMessage() {
        const message = chatInput.value.trim();
        if (message && isStudying) {
            socket.emit('send_message', {
                course_id: currentCourseId,
                topic: currentTopic,
                user_id: currentUserId, // Send ID so server knows who sent it
                message: message
            });
            chatInput.value = ''; // Clear input
        }
    }

    sendChatBtn.addEventListener('click', sendMessage);
    
    // Allow pressing "Enter" to send
    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') sendMessage();
    });

    // 2. Receive Message (Listen for server event)
    socket.on('receive_message', function(data) {
        const isMe = (data.user_id === currentUserId);
        
        const msgDiv = document.createElement('div');
        msgDiv.className = `d-flex flex-column mb-2 ${isMe ? 'align-items-end' : 'align-items-start'}`;
        
        msgDiv.innerHTML = `
            <div class="small text-muted mb-0" style="font-size: 0.75rem;">
                ${isMe ? 'You' : data.user_name}
            </div>
            <div class="p-2 rounded text-white ${isMe ? 'bg-primary' : 'bg-secondary'}" 
                 style="max-width: 80%; word-wrap: break-word;">
                ${data.message}
            </div>
        `;
        
        chatContainer.appendChild(msgDiv);
        // Auto-scroll to bottom
        chatContainer.scrollTop = chatContainer.scrollHeight;
    });
    // Capture course ID when "Study Now" button is clicked
    studyNowBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            resetModalState();
            currentCourseId = this.getAttribute('data-course-id');
            console.log('Selected course ID:', currentCourseId);
        });
    });
    
    // Start studying - handle button click
    startStudyingBtn.addEventListener('click', function(e) {
        e.preventDefault();
        
        const topic = studyTopic.value.trim();
        
        if (!topic) {
            alert('Please enter a topic');
            return;
        }
        
        if (!currentCourseId) {
            alert('System Error: Course ID not found.');
            return;
        }

        if (!currentUserId) {
            alert('System Error: User ID not found. Please try logging out and back in.');
            return;
        }
        
        currentTopic = topic;
        isStudying = true;
        
        // Show loading state
        document.getElementById('topicInputSection').style.display = 'none';
        document.getElementById('peerListSection').style.display = 'block';
        document.getElementById('peerList').innerHTML = '<div class="list-group-item text-center"><span class="spinner-border spinner-border-sm me-2"></span>Connecting to peers...</div>';
        
        startStudyingBtn.style.display = 'none';
        leaveStudyBtn.style.display = 'inline-block';
        
        // ✅ FIX: Send 'user_id' explicitly
        socket.emit('join_room', {
            course_id: currentCourseId,
            topic: currentTopic,
            user_id: currentUserId  // <--- MANUAL ID PASS
        }, function(response) {
            if (response && response.success) {
                console.log('Successfully joined room');
            } else {
                console.error('Failed to join room:', response);
                // Show the actual error message from server
                alert('Failed to join: ' + (response.message || 'Unknown error'));
                resetModalState();
            }
        });
    });
    
    // Leave study room
    leaveStudyBtn.addEventListener('click', function(e) {
        e.preventDefault();
        leaveRoom();
        resetModalState();
    });
    
    // Close modal button
    closeStudyBtn.addEventListener('click', function(e) {
        e.preventDefault();
        if (isStudying) leaveRoom();
        resetModalState();
    });
    
    studyModal.addEventListener('hidden.bs.modal', function() {
        if (isStudying) leaveRoom();
        resetModalState();
    });
});

function leaveRoom() {
    if (currentCourseId && currentTopic) {
        socket.emit('leave_room', {
            course_id: currentCourseId,
            topic: currentTopic,
            user_id: currentUserId
        });
    }
    isStudying = false;
}

function resetModalState() {
    document.getElementById('studyTopic').value = '';
    document.getElementById('topicInputSection').style.display = 'block';
    document.getElementById('peerListSection').style.display = 'none';
    document.getElementById('startStudyingBtn').style.display = 'inline-block';
    document.getElementById('leaveStudyBtn').style.display = 'none';
    document.getElementById('peerList').innerHTML = '<div class="list-group-item text-muted text-center">Loading peers...</div>';
    document.getElementById('chatContainer').innerHTML = '<div class="text-center text-muted small mt-auto"><em>Start the conversation...</em></div>';
    currentCourseId = null;
    currentTopic = null;
}

// Socket Handlers
socket.on('join_room_success', function(data) { updatePeerList(data.peers); });
socket.on('update_peers', function(data) { updatePeerList(data.peers); });
socket.on('user_joined_room', function(data) { updatePeerList(data.peers); });
socket.on('user_left_room', function(data) { updatePeerList(data.peers); });
socket.on('error', function(data) {
    console.error('Socket error:', data);
    isStudying = false;
    resetModalState();
});

function updatePeerList(peers) {
    const peerList = document.getElementById('peerList');
    if (!peers || peers.length === 0) {
        peerList.innerHTML = '<div class="list-group-item text-muted text-center">👤 You are studying alone</div>';
        return;
    }
    peerList.innerHTML = '';
    peers.forEach((peer) => {
        const isMe = (peer.user_id === currentUserId);
        const peerItem = document.createElement('div');
        peerItem.className = 'list-group-item d-flex justify-content-between align-items-center';
        peerItem.innerHTML = `
            <span>
                <span class="badge bg-success me-2">●</span>
                <strong>${peer.name}</strong> ${isMe ? '<span class="text-muted small">(You)</span>' : ''}
            </span>
            <small class="text-muted">studying</small>
        `;
        peerList.appendChild(peerItem);
    });
}