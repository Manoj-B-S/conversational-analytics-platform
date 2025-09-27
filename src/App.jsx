import React, { useState } from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import FileUpload from './components/FileUpload';
import DataPreview from './components/DataPreview';
import ChatInterface from './components/ChatInterface';
import { uploadFile, getFileInfo, getDataPreview } from './services/api';
import { Brain, FileSpreadsheet, MessageSquare } from 'lucide-react';

const queryClient = new QueryClient();

function AppContent() {
  const [currentFile, setCurrentFile] = useState(null);
  const [fileInfo, setFileInfo] = useState(null);
  const [dataPreview, setDataPreview] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);
  const [activeTab, setActiveTab] = useState('preview');

  const handleFileUpload = async (file) => {
    setIsUploading(true);
    setUploadError(null);

    try {
      const uploadResponse = await uploadFile(file);
      setCurrentFile(uploadResponse);

      // Get file info and preview
      const [infoResponse, previewResponse] = await Promise.all([
        getFileInfo(uploadResponse.file_id),
        getDataPreview(uploadResponse.file_id)
      ]);

      setFileInfo(infoResponse);
      setDataPreview(previewResponse);
      setActiveTab('preview');
    } catch (error) {
      console.error('Upload error:', error);
      setUploadError(error.response?.data?.detail || 'Failed to upload file. Please try again.');
    } finally {
      setIsUploading(false);
    }
  };

  const resetApp = () => {
    setCurrentFile(null);
    setFileInfo(null);
    setDataPreview(null);
    setUploadError(null);
    setActiveTab('preview');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-primary-100 rounded-lg">
                <Brain className="h-6 w-6 text-primary-600" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">Excel AI Analyzer</h1>
                <p className="text-sm text-gray-600">Upload Excel files and ask questions in natural language</p>
              </div>
            </div>
            
            {currentFile && (
              <button
                onClick={resetApp}
                className="btn-secondary"
              >
                Upload New File
              </button>
            )}
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {!currentFile ? (
          /* Upload Section */
          <div className="text-center">
            <div className="mb-8">
              <h2 className="text-3xl font-bold text-gray-900 mb-4">
                Analyze Your Excel Data with AI
              </h2>
              <p className="text-lg text-gray-600 max-w-2xl mx-auto">
                Upload any Excel file and ask complex business questions in natural language. 
                Our AI will analyze your data and provide insights with charts and tables.
              </p>
            </div>
            
            <FileUpload
              onFileUpload={handleFileUpload}
              isUploading={isUploading}
              error={uploadError}
            />
            
            {/* Features */}
            <div className="mt-16 grid md:grid-cols-3 gap-8">
              <div className="text-center">
                <div className="p-3 bg-primary-100 rounded-full w-12 h-12 mx-auto mb-4 flex items-center justify-center">
                  <FileSpreadsheet className="h-6 w-6 text-primary-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Smart File Processing</h3>
                <p className="text-gray-600">
                  Handles any Excel format, cleans dirty data, and manages unnamed columns automatically.
                </p>
              </div>
              
              <div className="text-center">
                <div className="p-3 bg-primary-100 rounded-full w-12 h-12 mx-auto mb-4 flex items-center justify-center">
                  <MessageSquare className="h-6 w-6 text-primary-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Natural Language Queries</h3>
                <p className="text-gray-600">
                  Ask questions in plain English and get intelligent answers with relevant visualizations.
                </p>
              </div>
              
              <div className="text-center">
                <div className="p-3 bg-primary-100 rounded-full w-12 h-12 mx-auto mb-4 flex items-center justify-center">
                  <Brain className="h-6 w-6 text-primary-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">AI-Powered Insights</h3>
                <p className="text-gray-600">
                  Advanced AI understands context and provides meaningful business insights from your data.
                </p>
              </div>
            </div>
          </div>
        ) : (
          /* Analysis Section */
          <div className="space-y-6">
            {/* Tabs */}
            <div className="border-b border-gray-200">
              <nav className="-mb-px flex space-x-8">
                <button
                  onClick={() => setActiveTab('preview')}
                  className={`py-2 px-1 border-b-2 font-medium text-sm ${
                    activeTab === 'preview'
                      ? 'border-primary-500 text-primary-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  Data Preview
                </button>
                <button
                  onClick={() => setActiveTab('chat')}
                  className={`py-2 px-1 border-b-2 font-medium text-sm ${
                    activeTab === 'chat'
                      ? 'border-primary-500 text-primary-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  AI Chat
                </button>
              </nav>
            </div>

            {/* Tab Content */}
            {activeTab === 'preview' && (
              <DataPreview fileInfo={fileInfo} preview={dataPreview} />
            )}
            
            {activeTab === 'chat' && (
              <div className="bg-white rounded-xl shadow-sm border border-gray-200 h-[600px]">
                <ChatInterface fileId={currentFile.file_id} />
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AppContent />
    </QueryClientProvider>
  );
}

export default App;