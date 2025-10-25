from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
import PyPDF2
import os

app = Flask(__name__)

# =============== ĐIỀN API KEY GEMINI VÀO ĐÂY ===============
GEMINI_API_KEY = "AIzaSyByU4pHil7Kpp0gpkMefWomqSj_u8pnwz8"  # <-- Thay bằng API key của bạn
# ===========================================================

# Cấu hình Gemini AI
genai.configure(api_key=GEMINI_API_KEY)

# Cấu hình môn học
SUBJECTS = {
    'toan': {'name': 'Toán Học', 'color': '#3b82f6'},
    'li': {'name': 'Vật Lý', 'color': '#8b5cf6'},
    'hoa': {'name': 'Hóa Học', 'color': '#10b981'},
    'sinh': {'name': 'Sinh Học', 'color': '#22c55e'},
    'tin': {'name': 'Tin Học', 'color': '#06b6d4'},
    'van': {'name': 'Ngữ Văn', 'color': '#f59e0b'},
    'su': {'name': 'Lịch Sử', 'color': '#ef4444'},
    'dia': {'name': 'Địa Lý', 'color': '#14b8a6'}
}

DATASET_PATH = 'datasets'

# Cache để lưu dữ liệu đã load
datasets_cache = {}


def load_dataset(subject):
    """Load dữ liệu từ data.txt và các file PDF của môn học"""
    if subject in datasets_cache:
        return datasets_cache[subject]
    
    dataset_text = ""
    subject_path = os.path.join(DATASET_PATH, subject)
    
    if not os.path.exists(subject_path):
        return ""
    
    # Đọc file data.txt
    txt_file = os.path.join(subject_path, 'data.txt')
    if os.path.exists(txt_file):
        with open(txt_file, 'r', encoding='utf-8') as f:
            dataset_text += f.read() + "\n\n"
    
    # Đọc tất cả file PDF
    for filename in os.listdir(subject_path):
        if filename.endswith('.pdf'):
            pdf_path = os.path.join(subject_path, filename)
            try:
                with open(pdf_path, 'rb') as pdf_file:
                    pdf_reader = PyPDF2.PdfReader(pdf_file)
                    for page in pdf_reader.pages:
                        text = page.extract_text()
                        if text:
                            dataset_text += text + "\n"
            except Exception as e:
                print(f"Lỗi đọc PDF {filename}: {e}")
    
    datasets_cache[subject] = dataset_text
    return dataset_text


def create_prompt(subject, question, dataset):
    """Tạo prompt cho Gemini AI"""
    subject_name = SUBJECTS[subject]['name']
    
    if dataset.strip():
        prompt = f"""Bạn là trợ lý AI chuyên môn {subject_name}. 

DỮ LIỆU KIẾN THỨC CỦA BẠN:
{dataset}

HỌC SINH HỎI: {question}

HƯỚNG DẪN TRẢ LỜI:
- Ưu tiên trả lời dựa trên dữ liệu kiến thức được cung cấp ở trên
- Nếu câu hỏi không có trong dữ liệu, hãy sử dụng kiến thức chung của bạn
- Giải thích chi tiết, dễ hiểu
- Sử dụng ví dụ minh họa nếu cần
- Trả lời bằng tiếng Việt

TRẢ LỜI:"""
    else:
        prompt = f"""Bạn là trợ lý AI chuyên môn {subject_name}.

HỌC SINH HỎI: {question}

HƯỚNG DẪN TRẢ LỜI:
- Giải thích chi tiết, dễ hiểu
- Sử dụng ví dụ minh họa nếu cần
- Trả lời bằng tiếng Việt

TRẢ LỜI:"""
    
    return prompt


@app.route('/')
def index():
    """Trang chủ"""
    return render_template('index.html', subjects=SUBJECTS)


@app.route('/chat', methods=['POST'])
def chat():
    """API xử lý chat"""
    try:
        data = request.json
        subject = data.get('subject')
        question = data.get('question')
        
        if not subject or not question:
            return jsonify({'error': 'Thiếu thông tin môn học hoặc câu hỏi'}), 400
        
        if subject not in SUBJECTS:
            return jsonify({'error': 'Môn học không hợp lệ'}), 400
        
        # Load dataset của môn học
        dataset = load_dataset(subject)
        
        # Tạo prompt
        prompt = create_prompt(subject, question, dataset)
        
        # Gọi Gemini AI
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        response = model.generate_content(prompt)
        
        answer = response.text
        
        return jsonify({
            'success': True,
            'answer': answer,
            'subject': SUBJECTS[subject]['name'],
            'has_dataset': bool(dataset.strip())
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Lỗi: {str(e)}'
        }), 500


@app.route('/reload-dataset/<subject>', methods=['POST'])
def reload_dataset(subject):
    """API reload dataset cho môn học"""
    try:
        if subject in datasets_cache:
            del datasets_cache[subject]
        
        dataset = load_dataset(subject)
        
        return jsonify({
            'success': True,
            'message': f'Đã reload dataset môn {SUBJECTS[subject]["name"]}',
            'dataset_size': len(dataset)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    # Tạo thư mục datasets nếu chưa có
    os.makedirs(DATASET_PATH, exist_ok=True)
    for subject in SUBJECTS.keys():
        subject_path = os.path.join(DATASET_PATH, subject)
        os.makedirs(subject_path, exist_ok=True)
        
        # Tạo file data.txt mẫu nếu chưa có
        data_file = os.path.join(subject_path, 'data.txt')
        if not os.path.exists(data_file):
            with open(data_file, 'w', encoding='utf-8') as f:
                f.write(f"# Dữ liệu môn {SUBJECTS[subject]['name']}\n\n")
                f.write("Thêm nội dung kiến thức tại đây...\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)