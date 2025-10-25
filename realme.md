ai_learning_system/
│
├── app.py                    # File chính - chứa Flask app và routes
│
├── config.py                 # Cấu hình API Gemini
│
├── requirements.txt          # Thư viện cần cài
│
├── datasets/                 # Dữ liệu môn học
│   ├── toan/
│   │   ├── data.txt
│   │   └── *.pdf
│   ├── li/
│   │   ├── data.txt
│   │   └── *.pdf
│   ├── hoa/
│   │   ├── data.txt
│   │   └── *.pdf
│   ├── sinh/
│   │   ├── data.txt
│   │   └── *.pdf
│   ├── tin/
│   │   ├── data.txt
│   │   └── *.pdf
│   ├── van/
│   │   ├── data.txt
│   │   └── *.pdf
│   ├── su/
│   │   ├── data.txt
│   │   └── *.pdf
│   └── dia/
│       ├── data.txt
│       └── *.pdf
│
├── static/                   # CSS, JS, Images
│   ├── style.css
│   └── script.js
│
└── templates/                # HTML
    └── index.html           # Trang duy nhất (single page app)