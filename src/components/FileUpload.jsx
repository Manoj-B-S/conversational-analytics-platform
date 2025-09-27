import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileSpreadsheet, CircleAlert as AlertCircle } from 'lucide-react';
import { cn } from '../utils/cn';

const FileUpload = ({ onFileUpload, isUploading, error }) => {
  const onDrop = useCallback((acceptedFiles, rejectedFiles) => {
    if (rejectedFiles.length > 0) {
      return;
    }
    
    if (acceptedFiles.length > 0) {
      onFileUpload(acceptedFiles[0]);
    }
  }, [onFileUpload]);

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: {
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
      'text/csv': ['.csv']
    },
    multiple: false,
    disabled: isUploading
  });

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div
        {...getRootProps()}
        className={cn(
          "border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200",
          isDragActive && !isDragReject && "border-primary-500 bg-primary-50",
          isDragReject && "border-red-500 bg-red-50",
          !isDragActive && "border-gray-300 hover:border-gray-400",
          isUploading && "opacity-50 cursor-not-allowed"
        )}
      >
        <input {...getInputProps()} />
        
        <div className="flex flex-col items-center space-y-4">
          {isUploading ? (
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
          ) : (
            <div className={cn(
              "p-3 rounded-full",
              isDragActive && !isDragReject && "bg-primary-100",
              isDragReject && "bg-red-100",
              !isDragActive && "bg-gray-100"
            )}>
              {isDragReject ? (
                <AlertCircle className="h-8 w-8 text-red-600" />
              ) : (
                <FileSpreadsheet className={cn(
                  "h-8 w-8",
                  isDragActive ? "text-primary-600" : "text-gray-600"
                )} />
              )}
            </div>
          )}
          
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              {isUploading ? 'Uploading...' : 'Upload your Excel file'}
            </h3>
            <p className="text-gray-600 mb-4">
              {isDragReject 
                ? 'Please upload a valid Excel file (.xlsx, .xls) or CSV file'
                : isDragActive 
                ? 'Drop your file here'
                : 'Drag and drop your file here, or click to browse'
              }
            </p>
            <p className="text-sm text-gray-500">
              Supports .xlsx, .xls, and .csv files up to 50MB
            </p>
          </div>
          
          {!isUploading && (
            <button
              type="button"
              className="btn-primary inline-flex items-center space-x-2"
            >
              <Upload className="h-4 w-4" />
              <span>Choose File</span>
            </button>
          )}
        </div>
      </div>
      
      {error && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
          <div className="flex items-center space-x-2">
            <AlertCircle className="h-5 w-5 text-red-600" />
            <p className="text-red-800">{error}</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default FileUpload;