# Excel AI Analyzer Platform

A comprehensive conversational interface platform where users can upload Excel files and ask complex business questions about their data in natural language. The system analyzes uploaded data and provides answers with relevant charts and tables.

## 🚀 Features

- **Smart File Processing**: Handles any Excel format (.xlsx, .xls, .csv) and structure
- **Data Cleaning**: Automatically cleans dirty/inconsistent data formatting
- **Column Management**: Handles unnamed columns and sheets intelligently
- **AI-Powered Queries**: Natural language processing for complex business questions
- **Interactive Visualizations**: Dynamic charts and tables for data insights
- **Real-time Chat Interface**: Conversational AI assistant for data analysis

## 🛠 Tech Stack

- **Frontend**: React 19, Vite, TailwindCSS, Recharts
- **Backend**: Python, FastAPI, Pandas, SQLite
- **AI Processing**: Custom NLP query processor
- **Data Visualization**: Recharts for interactive charts

## 📋 Prerequisites

- Node.js 18+ and npm
- Python 3.8+
- Git

## 🚀 Quick Start

### 1. Clone and Setup Frontend

```bash
# Install frontend dependencies
npm install

# Start the frontend development server
npm run dev
```

### 2. Setup Backend

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Start the backend server
python start.py
```

### 3. Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 📁 Project Structure

```
excel-ai-platform/
├── src/                          # React frontend
│   ├── components/              # React components
│   │   ├── FileUpload.jsx      # File upload interface
│   │   ├── DataPreview.jsx     # Data preview and analysis
│   │   └── ChatInterface.jsx   # AI chat interface
│   ├── services/               # API services
│   └── utils/                  # Utility functions
├── backend/                     # Python backend
│   ├── main.py                 # FastAPI application
│   ├── start.py                # Server startup script
│   ├── requirements.txt        # Python dependencies
│   └── uploads/                # File upload directory
└── README.md
```

## 🔧 Key Features Explained

### Smart Data Processing

The platform automatically handles:
- **Unnamed Columns**: Generates meaningful column names
- **Data Type Detection**: Automatically converts strings to numbers/dates
- **Missing Data**: Intelligent filling strategies
- **Dirty Data**: Cleans formatting issues

### Natural Language Queries

Ask questions like:
- "What's the average sales by month?"
- "Show me the top 10 customers by revenue"
- "Create a chart of product categories"
- "How many unique products do we have?"
- "What's the correlation between price and sales?"

### AI Query Processing

The system understands various query types:
- **Aggregations**: Average, sum, count, min, max
- **Filtering**: Top/bottom N records
- **Visualizations**: Automatic chart generation
- **Statistical Analysis**: Correlations, distributions
- **Data Exploration**: Unique values, data types

## 🎯 Usage Examples

### 1. Upload a File
- Drag and drop any Excel/CSV file
- System automatically processes and cleans the data
- View data preview and column analysis

### 2. Ask Questions
- "What are the top 5 sales regions?"
- "Show me a chart of monthly revenue trends"
- "How many customers bought more than $1000?"
- "What's the average order value by product category?"

### 3. Get Insights
- Receive natural language answers
- View interactive charts and graphs
- Explore detailed data tables
- Understand data relationships

## Output pictures
<img width="1877" height="851" alt="Screenshot 2025-09-27 000646" src="https://github.com/user-attachments/assets/c3891a10-adb3-428d-84d9-5d1d10f06259" />

## 🔍 API Endpoints

- `POST /upload` - Upload and process Excel files
- `GET /files/{file_id}` - Get file information
- `GET /files/{file_id}/preview` - Get data preview
- `POST /query` - Process natural language queries

## 🛡 Error Handling

The platform handles:
- Invalid file formats
- Corrupted data
- Large file processing
- Network connectivity issues
- Malformed queries

## 🚀 Development

### Frontend Development
```bash
npm run dev          # Start development server
npm run build        # Build for production
npm run lint         # Run ESLint
```

### Backend Development
```bash
cd backend
python start.py      # Start with auto-reload
```

## 📊 Supported File Formats

- Excel (.xlsx, .xls)
- CSV (.csv)
- Maximum file size: 50MB

## 🎨 UI/UX Features

- **Responsive Design**: Works on all device sizes
- **Drag & Drop**: Intuitive file upload
- **Real-time Chat**: Instant AI responses
- **Interactive Charts**: Hover effects and tooltips
- **Clean Interface**: Modern, professional design

## 🔮 Future Enhancements

- Support for more file formats (JSON, XML)
- Advanced statistical analysis
- Machine learning insights
- Data export capabilities
- Multi-sheet Excel support
- User authentication
- Data persistence
- Advanced visualization options

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the API documentation at `/docs`
2. Review the error logs in the console
3. Ensure both frontend and backend servers are running
4. Verify file format compatibility

---

Built with ❤️ using React, FastAPI, and AI-powered data analysis.
