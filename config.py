import os
from dotenv import load_dotenv

# Load biến môi trường từ file .env
load_dotenv()

# API Key Gemini AI
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', 'AIzaSyByU4pHil7Kpp0gpkMefWomqSj_u8pnwz8')

# Cấu hình môn học
SUBJECTS = {
    'toan': {
        'name': 'Toán Học',
        'icon': '📐',
        'color': '#3b82f6'
    },
    'li': {
        'name': 'Vật Lý',
        'icon': '⚛️',
        'color': '#8b5cf6'
    },
    'hoa': {
        'name': 'Hóa Học',
        'icon': '🧪',
        'color': '#10b981'
    },
    'sinh': {
        'name': 'Sinh Học',
        'icon': '🧬',
        'color': '#22c55e'
    },
    'tin': {
        'name': 'Tin Học',
        'icon': '💻',
        'color': '#06b6d4'
    },
    'van': {
        'name': 'Ngữ Văn',
        'icon': '📚',
        'color': '#f59e0b'
    },
    'su': {
        'name': 'Lịch Sử',
        'icon': '📜',
        'color': '#ef4444'
    },
    'dia': {
        'name': 'Địa Lý',
        'icon': '🌍',
        'color': '#14b8a6'
    }
}

# Thư mục dataset
DATASET_PATH = 'datasets'