// Biến toàn cục
let currentSubject = null;

// DOM elements
const subjectButtons = document.querySelectorAll('.subject-btn');
const subjectTitle = document.getElementById('subject-title');
const datasetStatus = document.getElementById('dataset-status');
const chatMessages = document.getElementById('chat-messages');
const questionInput = document.getElementById('question-input');
const sendBtn = document.getElementById('send-btn');
const loadingOverlay = document.getElementById('loading-overlay');

// Khởi tạo
document.addEventListener('DOMContentLoaded', function() {
    // Xử lý click chọn môn học
    subjectButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            selectSubject(this.dataset.subject);
        });
    });

    // Xử lý gửi câu hỏi
    sendBtn.addEventListener('click', sendQuestion);
    
    // Xử lý Enter để gửi (Shift+Enter để xuống dòng)
    questionInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendQuestion();
        }
    });
});

// Chọn môn học
function selectSubject(subject) {
    currentSubject = subject;
    
    // Cập nhật active state
    subjectButtons.forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.subject === subject) {
            btn.classList.add('active');
        }
    });
    
    // Lấy tên môn học
    const subjectName = document.querySelector(`[data-subject="${subject}"]`).textContent;
    subjectTitle.textContent = `Môn ${subjectName}`;
    
    // Enable input
    questionInput.disabled = false;
    sendBtn.disabled = false;
    questionInput.focus();
    
    // Clear chat và hiển thị thông báo
    chatMessages.innerHTML = `
        <div class="welcome-message">
            <h2>Môn ${subjectName}</h2>
            <p>Bạn có thể hỏi bất kỳ câu hỏi nào về ${subjectName}</p>
        </div>
    `;
    
    // Cập nhật status (giả định có data)
    datasetStatus.textContent = 'Đã tải dữ liệu';
    datasetStatus.className = 'status-badge has-data';
}

// Gửi câu hỏi
async function sendQuestion() {
    const question = questionInput.value.trim();
    
    if (!question || !currentSubject) {
        return;
    }
    
    // Hiển thị câu hỏi của user
    addMessage(question, 'user');
    
    // Clear input
    questionInput.value = '';
    
    // Disable input khi đang xử lý
    questionInput.disabled = true;
    sendBtn.disabled = true;
    showLoading(true);
    
    try {
        // Gọi API
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                subject: currentSubject,
                question: question
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Hiển thị câu trả lời
            addMessage(data.answer, 'ai');
            
            // Cập nhật status
            if (data.has_dataset) {
                datasetStatus.textContent = 'Trả lời từ dữ liệu';
                datasetStatus.className = 'status-badge has-data';
            } else {
                datasetStatus.textContent = 'Trả lời từ AI';
                datasetStatus.className = 'status-badge no-data';
            }
        } else {
            addMessage(`Lỗi: ${data.error}`, 'error');
        }
        
    } catch (error) {
        addMessage(`Lỗi kết nối: ${error.message}`, 'error');
    } finally {
        // Enable lại input
        questionInput.disabled = false;
        sendBtn.disabled = false;
        questionInput.focus();
        showLoading(false);
    }
}

// Thêm message vào chat
function addMessage(text, type) {
    // Xóa welcome message nếu có
    const welcomeMsg = chatMessages.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message message-${type}`;
    
    let label = '';
    if (type === 'user') {
        label = 'Bạn';
    } else if (type === 'ai') {
        label = 'AI';
    } else if (type === 'error') {
        label = 'Lỗi';
    }
    
    messageDiv.innerHTML = `
        <div class="message-label">${label}</div>
        <div class="message-bubble">${formatMessage(text)}</div>
    `;
    
    chatMessages.appendChild(messageDiv);
    
    // Render MathJax nếu có
    if (typeof MathJax !== 'undefined' && type === 'ai') {
        MathJax.typesetPromise([messageDiv]).catch((err) => console.log(err));
    }
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Format message (chuẩn hóa và làm đẹp)
function formatMessage(text) {
    // Loại bỏ ký tự Markdown
    text = text.replace(/\*\*\*/g, ''); // Loại bỏ ***
    text = text.replace(/\*\*/g, '');   // Loại bỏ **
    text = text.replace(/\*/g, '');     // Loại bỏ *
    text = text.replace(/###/g, '');    // Loại bỏ ###
    text = text.replace(/##/g, '');     // Loại bỏ ##
    text = text.replace(/#/g, '');      // Loại bỏ #
    
    // Chuyển đổi công thức toán học
    // Ví dụ: v^2 -> v²
    text = text.replace(/\^2/g, '²');
    text = text.replace(/\^3/g, '³');
    text = text.replace(/\^1/g, '¹');
    
    // Format các ký hiệu toán học đặc biệt
    text = text.replace(/\*/g, '×');     // Nhân
    text = text.replace(/\//g, '÷');     // Chia (tùy chọn)
    text = text.replace(/<=/g, '≤');     // Nhỏ hơn hoặc bằng
    text = text.replace(/>=/g, '≥');     // Lớn hơn hoặc bằng
    text = text.replace(/!=/g, '≠');     // Khác
    
    // Xuống dòng
    text = text.replace(/\n\n/g, '<br><br>'); // Xuống 2 dòng
    text = text.replace(/\n/g, '<br>');        // Xuống 1 dòng
    
    return text;
}

// Hiển thị loading
function showLoading(show) {
    if (show) {
        loadingOverlay.classList.add('show');
    } else {
        loadingOverlay.classList.remove('show');
    }
}