from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
import PyPDF2
import os
from dotenv import load_dotenv

# Load bien moi truong tu file .env
load_dotenv()

app = Flask(__name__)

# Lay API key tu bien moi truong
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("Thieu GEMINI_API_KEY! Hay them vao file .env")

# Cau hinh Gemini AI
genai.configure(api_key=GEMINI_API_KEY)

# Cau hinh mon hoc
SUBJECTS = {
    'toan': {'name': 'Toan Hoc', 'color': '#3b82f6'},
    'li': {'name': 'Vat Ly', 'color': '#8b5cf6'},
    'hoa': {'name': 'Hoa Hoc', 'color': '#10b981'},
    'sinh': {'name': 'Sinh Hoc', 'color': '#22c55e'},
    'tin': {'name': 'Tin Hoc', 'color': '#06b6d4'},
    'van': {'name': 'Ngu Van', 'color': '#f59e0b'},
    'su': {'name': 'Lich Su', 'color': '#ef4444'},
    'dia': {'name': 'Dia Ly', 'color': '#14b8a6'}
}

DATASET_PATH = 'datasets'
datasets_cache = {}


def load_dataset(subject):
    if subject in datasets_cache:
        return datasets_cache[subject]

    dataset_text = ""
    subject_path = os.path.join(DATASET_PATH, subject)

    if not os.path.exists(subject_path):
        return ""

    txt_file = os.path.join(subject_path, 'data.txt')
    if os.path.exists(txt_file):
        with open(txt_file, 'r', encoding='utf-8') as f:
            dataset_text += f.read() + "\n\n"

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
                print(f"Loi doc PDF {filename}: {e}")

    datasets_cache[subject] = dataset_text
    return dataset_text


def create_prompt(subject, question, dataset):
    subject_name = SUBJECTS[subject]['name']

    if dataset.strip():
        prompt = f"""Ban la tro ly AI chuyen mon {subject_name}.

DU LIEU KIEN THUC:
{dataset}

HOC SINH HOI: {question}

HUONG DAN TRA LOI:
- Uu tien tra loi dua tren du lieu kien thuc duoc cung cap
- Neu cau hoi khong co trong du lieu, hay su dung kien thuc chung
- Giai thich chi tiet, de hieu
- Su dung vi du minh hoa neu can
- Tra loi bang tieng Viet

TRA LOI:"""
    else:
        prompt = f"""Ban la tro ly AI chuyen mon {subject_name}.

HOC SINH HOI: {question}

HUONG DAN TRA LOI:
- Giai thich chi tiet, de hieu
- Su dung vi du minh hoa neu can
- Tra loi bang tieng Viet

TRA LOI:"""

    return prompt


@app.route('/')
def index():
    return render_template('index.html', subjects=SUBJECTS)


@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        subject = data.get('subject')
        question = data.get('question')

        if not subject or not question:
            return jsonify({'error': 'Thieu thong tin mon hoc hoac cau hoi'}), 400

        if subject not in SUBJECTS:
            return jsonify({'error': 'Mon hoc khong hop le'}), 400

        dataset = load_dataset(subject)
        prompt = create_prompt(subject, question, dataset)

        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(prompt)

        return jsonify({
            'success': True,
            'answer': response.text,
            'subject': SUBJECTS[subject]['name'],
            'has_dataset': bool(dataset.strip())
        })

    except Exception as e:
        return jsonify({'success': False, 'error': f'Loi: {str(e)}'}), 500


@app.route('/reload-dataset/<subject>', methods=['POST'])
def reload_dataset(subject):
    try:
        if subject in datasets_cache:
            del datasets_cache[subject]

        dataset = load_dataset(subject)

        return jsonify({
            'success': True,
            'message': f'Da reload dataset mon {SUBJECTS[subject]["name"]}',
            'dataset_size': len(dataset)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    os.makedirs(DATASET_PATH, exist_ok=True)
    for subject in SUBJECTS.keys():
        subject_path = os.path.join(DATASET_PATH, subject)
        os.makedirs(subject_path, exist_ok=True)

        data_file = os.path.join(subject_path, 'data.txt')
        if not os.path.exists(data_file):
            with open(data_file, 'w', encoding='utf-8') as f:
                f.write(f"# Du lieu mon {SUBJECTS[subject]['name']}\n\n")
                f.write("Them noi dung kien thuc tai day...\n")

    app.run(debug=True, host='0.0.0.0', port=5000)