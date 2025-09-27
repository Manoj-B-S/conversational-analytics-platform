from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pandas as pd
import numpy as np
import sqlite3
import os
import uuid
import json
from datetime import datetime
from typing import Optional, Dict, Any, List
import logging
from pydantic import BaseModel
import io
import re
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
# ...existing imports...

app = FastAPI(title="Excel AI Analyzer", version="1.0.0")

from fastapi.staticfiles import StaticFiles
app.mount("/", StaticFiles(directory="../dist", html=True), name="static")

# ...rest of your code...
# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Excel AI Analyzer", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
DATABASE_PATH = "data.db"
UPLOAD_DIR = "uploads"

# Create directories
os.makedirs(UPLOAD_DIR, exist_ok=True)

def init_db():
    """Initialize the database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS files (
            id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            original_filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            rows INTEGER,
            columns INTEGER,
            size TEXT,
            column_info TEXT
        )
    """)
    
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

class QueryRequest(BaseModel):
    file_id: str
    query: str

class DataProcessor:
    """Handles data processing and cleaning"""
    
    @staticmethod
    def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
        """Clean and standardize column names"""
        new_columns = []
        for i, col in enumerate(df.columns):
            if pd.isna(col) or str(col).strip() == '' or str(col).startswith('Unnamed'):
                new_columns.append(f'Column_{i+1}')
            else:
                # Clean the column name
                clean_name = re.sub(r'[^\w\s]', '_', str(col))
                clean_name = re.sub(r'\s+', '_', clean_name)
                clean_name = clean_name.strip('_')
                new_columns.append(clean_name if clean_name else f'Column_{i+1}')
        
        df.columns = new_columns
        return df
    
    @staticmethod
    def detect_and_convert_types(df: pd.DataFrame) -> pd.DataFrame:
        """Detect and convert data types"""
        for col in df.columns:
            # Skip if column is already numeric
            if df[col].dtype in ['int64', 'float64']:
                continue
                
            # Try to convert to numeric
            try:
                # Remove common non-numeric characters
                cleaned = df[col].astype(str).str.replace(r'[,$%]', '', regex=True)
                numeric_series = pd.to_numeric(cleaned, errors='coerce')
                
                # If more than 50% of values are numeric, convert the column
                if numeric_series.notna().sum() / len(df) > 0.5:
                    df[col] = numeric_series
                    continue
            except:
                pass
            
            # Try to convert to datetime
            try:
                datetime_series = pd.to_datetime(df[col], errors='coerce', infer_datetime_format=True)
                if datetime_series.notna().sum() / len(df) > 0.5:
                    df[col] = datetime_series
                    continue
            except:
                pass
        
        return df
    
    @staticmethod
    def handle_missing_data(df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing data intelligently"""
        for col in df.columns:
            if df[col].dtype in ['int64', 'float64']:
                # For numeric columns, fill with median
                df[col] = df[col].fillna(df[col].median())
            elif df[col].dtype == 'object':
                # For text columns, fill with mode or 'Unknown'
                mode_val = df[col].mode()
                fill_val = mode_val[0] if len(mode_val) > 0 else 'Unknown'
                df[col] = df[col].fillna(fill_val)
            else:
                # For other types, forward fill
                df[col] = df[col].fillna(method='ffill')
        
        return df

class AIQueryProcessor:
    """Processes natural language queries and generates responses"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
        self.text_columns = df.select_dtypes(include=['object']).columns.tolist()
        self.datetime_columns = df.select_dtypes(include=['datetime64']).columns.tolist()
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """Process natural language query and return response"""
        query_lower = query.lower()
        
        try:
            # Pattern matching for different types of queries
            if any(word in query_lower for word in ['average', 'mean', 'avg']):
                return self._handle_average_query(query_lower)
            elif any(word in query_lower for word in ['sum', 'total']):
                return self._handle_sum_query(query_lower)
            elif any(word in query_lower for word in ['count', 'how many']):
                return self._handle_count_query(query_lower)
            elif any(word in query_lower for word in ['max', 'maximum', 'highest', 'largest']):
                return self._handle_max_query(query_lower)
            elif any(word in query_lower for word in ['min', 'minimum', 'lowest', 'smallest']):
                return self._handle_min_query(query_lower)
            elif any(word in query_lower for word in ['chart', 'graph', 'plot', 'visualize', 'show']):
                return self._handle_chart_query(query_lower)
            elif any(word in query_lower for word in ['top', 'bottom', 'first', 'last']):
                return self._handle_top_bottom_query(query_lower)
            elif any(word in query_lower for word in ['unique', 'distinct']):
                return self._handle_unique_query(query_lower)
            elif any(word in query_lower for word in ['correlation', 'relationship']):
                return self._handle_correlation_query(query_lower)
            else:
                return self._handle_general_query(query_lower)
                
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "answer": f"I encountered an error processing your query: {str(e)}. Please try rephrasing your question.",
                "chart": None,
                "table": None
            }
    
    def _find_column_by_name(self, query: str) -> Optional[str]:
        """Find column name mentioned in query"""
        for col in self.df.columns:
            if col.lower() in query or col.lower().replace('_', ' ') in query:
                return col
        return None
    
    def _handle_average_query(self, query: str) -> Dict[str, Any]:
        """Handle average/mean queries"""
        column = self._find_column_by_name(query)
        
        if column and column in self.numeric_columns:
            avg_value = self.df[column].mean()
            return {
                "answer": f"The average of {column} is {avg_value:.2f}",
                "chart": None,
                "table": None
            }
        elif self.numeric_columns:
            # Show averages for all numeric columns
            averages = []
            for col in self.numeric_columns:
                averages.append({
                    "name": col,
                    "value": round(self.df[col].mean(), 2)
                })
            
            return {
                "answer": "Here are the averages for all numeric columns:",
                "chart": {
                    "type": "bar",
                    "data": averages,
                    "title": "Average Values by Column"
                },
                "table": {
                    "title": "Average Values",
                    "columns": ["Column", "Average"],
                    "data": [[item["name"], item["value"]] for item in averages]
                }
            }
        else:
            return {
                "answer": "I couldn't find any numeric columns to calculate averages for.",
                "chart": None,
                "table": None
            }
    
    def _handle_sum_query(self, query: str) -> Dict[str, Any]:
        """Handle sum/total queries"""
        column = self._find_column_by_name(query)
        
        if column and column in self.numeric_columns:
            total_value = self.df[column].sum()
            return {
                "answer": f"The total sum of {column} is {total_value:,.2f}",
                "chart": None,
                "table": None
            }
        elif self.numeric_columns:
            # Show sums for all numeric columns
            sums = []
            for col in self.numeric_columns:
                sums.append({
                    "name": col,
                    "value": round(self.df[col].sum(), 2)
                })
            
            return {
                "answer": "Here are the total sums for all numeric columns:",
                "chart": {
                    "type": "bar",
                    "data": sums,
                    "title": "Total Sums by Column"
                },
                "table": {
                    "title": "Total Sums",
                    "columns": ["Column", "Sum"],
                    "data": [[item["name"], item["value"]] for item in sums]
                }
            }
        else:
            return {
                "answer": "I couldn't find any numeric columns to calculate sums for.",
                "chart": None,
                "table": None
            }
    
    def _handle_count_query(self, query: str) -> Dict[str, Any]:
        """Handle count queries"""
        column = self._find_column_by_name(query)
        
        if column:
            if 'unique' in query or 'distinct' in query:
                unique_count = self.df[column].nunique()
                return {
                    "answer": f"There are {unique_count} unique values in {column}",
                    "chart": None,
                    "table": None
                }
            else:
                non_null_count = self.df[column].count()
                return {
                    "answer": f"There are {non_null_count} non-null values in {column}",
                    "chart": None,
                    "table": None
                }
        else:
            total_rows = len(self.df)
            return {
                "answer": f"The dataset contains {total_rows} rows and {len(self.df.columns)} columns",
                "chart": None,
                "table": None
            }
    
    def _handle_max_query(self, query: str) -> Dict[str, Any]:
        """Handle maximum value queries"""
        column = self._find_column_by_name(query)
        
        if column and column in self.numeric_columns:
            max_value = self.df[column].max()
            max_row = self.df[self.df[column] == max_value].iloc[0]
            
            return {
                "answer": f"The maximum value in {column} is {max_value}",
                "chart": None,
                "table": {
                    "title": f"Row with Maximum {column}",
                    "columns": list(self.df.columns),
                    "data": [max_row.tolist()]
                }
            }
        elif self.numeric_columns:
            maxes = []
            for col in self.numeric_columns:
                maxes.append({
                    "name": col,
                    "value": self.df[col].max()
                })
            
            return {
                "answer": "Here are the maximum values for all numeric columns:",
                "chart": {
                    "type": "bar",
                    "data": maxes,
                    "title": "Maximum Values by Column"
                },
                "table": None
            }
        else:
            return {
                "answer": "I couldn't find any numeric columns to find maximum values for.",
                "chart": None,
                "table": None
            }
    
    def _handle_min_query(self, query: str) -> Dict[str, Any]:
        """Handle minimum value queries"""
        column = self._find_column_by_name(query)
        
        if column and column in self.numeric_columns:
            min_value = self.df[column].min()
            min_row = self.df[self.df[column] == min_value].iloc[0]
            
            return {
                "answer": f"The minimum value in {column} is {min_value}",
                "chart": None,
                "table": {
                    "title": f"Row with Minimum {column}",
                    "columns": list(self.df.columns),
                    "data": [min_row.tolist()]
                }
            }
        elif self.numeric_columns:
            mins = []
            for col in self.numeric_columns:
                mins.append({
                    "name": col,
                    "value": self.df[col].min()
                })
            
            return {
                "answer": "Here are the minimum values for all numeric columns:",
                "chart": {
                    "type": "bar",
                    "data": mins,
                    "title": "Minimum Values by Column"
                },
                "table": None
            }
        else:
            return {
                "answer": "I couldn't find any numeric columns to find minimum values for.",
                "chart": None,
                "table": None
            }
    
    def _handle_chart_query(self, query: str) -> Dict[str, Any]:
        """Handle chart/visualization queries"""
        column = self._find_column_by_name(query)
        
        if column:
            if column in self.numeric_columns:
                # Create a histogram-like chart for numeric data
                value_counts = self.df[column].value_counts().head(10)
                chart_data = [{"name": str(k), "value": v} for k, v in value_counts.items()]
                
                return {
                    "answer": f"Here's a chart showing the distribution of {column}:",
                    "chart": {
                        "type": "bar",
                        "data": chart_data,
                        "title": f"Distribution of {column}"
                    },
                    "table": None
                }
            elif column in self.text_columns:
                # Create a bar chart for categorical data
                value_counts = self.df[column].value_counts().head(10)
                chart_data = [{"name": str(k), "value": v} for k, v in value_counts.items()]
                
                return {
                    "answer": f"Here's a chart showing the frequency of values in {column}:",
                    "chart": {
                        "type": "pie",
                        "data": chart_data,
                        "title": f"Distribution of {column}"
                    },
                    "table": None
                }
        
        # Default: show distribution of first numeric column
        if self.numeric_columns:
            col = self.numeric_columns[0]
            value_counts = self.df[col].value_counts().head(10)
            chart_data = [{"name": str(k), "value": v} for k, v in value_counts.items()]
            
            return {
                "answer": f"Here's a chart showing the distribution of {col}:",
                "chart": {
                    "type": "bar",
                    "data": chart_data,
                    "title": f"Distribution of {col}"
                },
                "table": None
            }
        
        return {
            "answer": "I couldn't create a chart with the available data. Please specify a column name.",
            "chart": None,
            "table": None
        }
    
    def _handle_top_bottom_query(self, query: str) -> Dict[str, Any]:
        """Handle top/bottom queries"""
        column = self._find_column_by_name(query)
        
        # Extract number from query
        import re
        numbers = re.findall(r'\d+', query)
        n = int(numbers[0]) if numbers else 5
        
        if column and column in self.numeric_columns:
            if 'top' in query or 'highest' in query or 'largest' in query:
                top_values = self.df.nlargest(n, column)
                answer = f"Here are the top {n} rows with highest {column} values:"
            else:
                top_values = self.df.nsmallest(n, column)
                answer = f"Here are the bottom {n} rows with lowest {column} values:"
            
            return {
                "answer": answer,
                "chart": None,
                "table": {
                    "title": f"Top {n} rows by {column}",
                    "columns": list(self.df.columns),
                    "data": top_values.values.tolist()
                }
            }
        elif column in self.text_columns:
            value_counts = self.df[column].value_counts()
            if 'top' in query:
                top_values = value_counts.head(n)
                answer = f"Here are the top {n} most frequent values in {column}:"
            else:
                top_values = value_counts.tail(n)
                answer = f"Here are the bottom {n} least frequent values in {column}:"
            
            chart_data = [{"name": str(k), "value": v} for k, v in top_values.items()]
            
            return {
                "answer": answer,
                "chart": {
                    "type": "bar",
                    "data": chart_data,
                    "title": f"Top {n} values in {column}"
                },
                "table": {
                    "title": f"Top {n} values in {column}",
                    "columns": [column, "Count"],
                    "data": [[k, v] for k, v in top_values.items()]
                }
            }
        
        return {
            "answer": f"Please specify a column name to find the top {n} values.",
            "chart": None,
            "table": None
        }
    
    def _handle_unique_query(self, query: str) -> Dict[str, Any]:
        """Handle unique/distinct queries"""
        column = self._find_column_by_name(query)
        
        if column:
            unique_values = self.df[column].unique()
            unique_count = len(unique_values)
            
            # Show first 20 unique values
            sample_values = unique_values[:20]
            
            return {
                "answer": f"Column {column} has {unique_count} unique values. Here are the first 20:",
                "chart": None,
                "table": {
                    "title": f"Unique values in {column}",
                    "columns": [column],
                    "data": [[str(val)] for val in sample_values]
                }
            }
        
        return {
            "answer": "Please specify a column name to find unique values.",
            "chart": None,
            "table": None
        }
    
    def _handle_correlation_query(self, query: str) -> Dict[str, Any]:
        """Handle correlation queries"""
        if len(self.numeric_columns) < 2:
            return {
                "answer": "I need at least 2 numeric columns to calculate correlations.",
                "chart": None,
                "table": None
            }
        
        # Calculate correlation matrix
        corr_matrix = self.df[self.numeric_columns].corr()
        
        # Convert to table format
        corr_data = []
        for i, col1 in enumerate(self.numeric_columns):
            for j, col2 in enumerate(self.numeric_columns):
                if i < j:  # Only show upper triangle
                    corr_data.append([col1, col2, round(corr_matrix.loc[col1, col2], 3)])
        
        return {
            "answer": "Here are the correlations between numeric columns:",
            "chart": None,
            "table": {
                "title": "Correlation Matrix",
                "columns": ["Column 1", "Column 2", "Correlation"],
                "data": corr_data
            }
        }
    
    def _handle_general_query(self, query: str) -> Dict[str, Any]:
        """Handle general queries"""
        # Provide dataset overview
        numeric_summary = {}
        for col in self.numeric_columns[:5]:  # Limit to first 5 numeric columns
            numeric_summary[col] = {
                "mean": round(self.df[col].mean(), 2),
                "min": self.df[col].min(),
                "max": self.df[col].max()
            }
        
        answer = f"I analyzed your dataset with {len(self.df)} rows and {len(self.df.columns)} columns.\n\n"
        answer += f"Numeric columns: {', '.join(self.numeric_columns[:5])}\n"
        answer += f"Text columns: {', '.join(self.text_columns[:5])}\n\n"
        answer += "Try asking specific questions like:\n"
        answer += "• What's the average of [column name]?\n"
        answer += "• Show me the top 10 values in [column name]\n"
        answer += "• Create a chart of [column name]\n"
        answer += "• How many unique values are in [column name]?"
        
        return {
            "answer": answer,
            "chart": None,
            "table": None
        }

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload and process Excel file"""
    try:
        # Validate file type
        if not file.filename.lower().endswith(('.xlsx', '.xls', '.csv')):
            raise HTTPException(status_code=400, detail="Only Excel (.xlsx, .xls) and CSV files are supported")
        
        # Generate unique file ID
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1]
        file_path = os.path.join(UPLOAD_DIR, f"{file_id}{file_extension}")
        
        # Save uploaded file
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Process the file
        try:
            if file.filename.lower().endswith('.csv'):
                df = pd.read_csv(file_path)
            else:
                df = pd.read_excel(file_path)
        except Exception as e:
            logger.error(f"Error reading file: {e}")
            raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")
        
        # Clean and process data
        processor = DataProcessor()
        df = processor.clean_column_names(df)
        df = processor.detect_and_convert_types(df)
        df = processor.handle_missing_data(df)
        
        # Save processed data as CSV for easier querying
        processed_path = os.path.join(UPLOAD_DIR, f"{file_id}_processed.csv")
        df.to_csv(processed_path, index=False)
        
        # Get file statistics
        file_size = os.path.getsize(file_path)
        size_str = f"{file_size / 1024 / 1024:.2f} MB" if file_size > 1024*1024 else f"{file_size / 1024:.2f} KB"
        
        # Analyze columns
        column_info = {}
        for col in df.columns:
            column_info[col] = {
                "dtype": str(df[col].dtype),
                "non_null_count": int(df[col].count()),
                "null_count": int(df[col].isnull().sum()),
                "unique_count": int(df[col].nunique())
            }
        
        # Store file info in database
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO files (id, filename, original_filename, file_path, rows, columns, size, column_info)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            file_id,
            f"{file_id}{file_extension}",
            file.filename,
            processed_path,
            len(df),
            len(df.columns),
            size_str,
            json.dumps(column_info)
        ))
        
        conn.commit()
        conn.close()
        
        return {
            "file_id": file_id,
            "filename": file.filename,
            "rows": len(df),
            "columns": len(df.columns),
            "size": size_str,
            "message": "File uploaded and processed successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.get("/files/{file_id}")
async def get_file_info(file_id: str):
    """Get file information"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM files WHERE id = ?", (file_id,))
    result = cursor.fetchone()
    conn.close()
    
    if not result:
        raise HTTPException(status_code=404, detail="File not found")
    
    column_info = json.loads(result[7]) if result[7] else {}
    
    return {
        "file_id": result[0],
        "filename": result[2],
        "rows": result[5],
        "columns": result[6],
        "size": result[7],
        "upload_date": result[4],
        "column_info": column_info
    }

@app.get("/files/{file_id}/preview")
async def get_data_preview(file_id: str, limit: int = 10):
    """Get data preview"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT file_path FROM files WHERE id = ?", (file_id,))
    result = cursor.fetchone()
    conn.close()
    
    if not result:
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        df = pd.read_csv(result[0])
        preview_df = df.head(limit)
        
        # Convert to JSON-serializable format
        data = []
        for _, row in preview_df.iterrows():
            row_data = []
            for val in row:
                if pd.isna(val):
                    row_data.append(None)
                elif isinstance(val, (np.integer, np.floating)):
                    row_data.append(float(val))
                else:
                    row_data.append(str(val))
            data.append(row_data)
        
        return {
            "columns": df.columns.tolist(),
            "data": data,
            "total_rows": len(df)
        }
        
    except Exception as e:
        logger.error(f"Preview error: {e}")
        raise HTTPException(status_code=500, detail=f"Error loading data preview: {str(e)}")

@app.post("/query")
async def query_data(request: QueryRequest):
    """Process natural language query"""
    try:
        # Get file path
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT file_path FROM files WHERE id = ?", (request.file_id,))
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Load data
        df = pd.read_csv(result[0])
        
        # Process query
        processor = AIQueryProcessor(df)
        response = processor.process_query(request.query)
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Query error: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.get("/")
async def root():
    return {"message": "Excel AI Analyzer API", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)