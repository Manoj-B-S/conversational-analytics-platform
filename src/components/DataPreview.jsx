import React from 'react';
import { Table, ChartBar as BarChart3, Info } from 'lucide-react';

const DataPreview = ({ fileInfo, preview }) => {
  if (!fileInfo || !preview) return null;

  return (
    <div className="space-y-6">
      {/* File Information */}
      <div className="card">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-primary-100 rounded-lg">
            <Info className="h-5 w-5 text-primary-600" />
          </div>
          <h3 className="text-lg font-semibold text-gray-900">File Information</h3>
        </div>
        
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <p className="text-sm text-gray-600">File Name</p>
            <p className="font-medium text-gray-900">{fileInfo.filename}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Rows</p>
            <p className="font-medium text-gray-900">{fileInfo.rows?.toLocaleString()}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Columns</p>
            <p className="font-medium text-gray-900">{fileInfo.columns}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Size</p>
            <p className="font-medium text-gray-900">{fileInfo.size}</p>
          </div>
        </div>
      </div>

      {/* Data Preview */}
      <div className="card">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-primary-100 rounded-lg">
            <Table className="h-5 w-5 text-primary-600" />
          </div>
          <h3 className="text-lg font-semibold text-gray-900">Data Preview</h3>
          <span className="text-sm text-gray-500">(First 10 rows)</span>
        </div>
        
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                {preview.columns?.map((column, index) => (
                  <th
                    key={index}
                    className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
                  >
                    {column}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {preview.data?.map((row, rowIndex) => (
                <tr key={rowIndex} className="hover:bg-gray-50">
                  {row.map((cell, cellIndex) => (
                    <td
                      key={cellIndex}
                      className="px-4 py-3 text-sm text-gray-900 whitespace-nowrap"
                    >
                      {cell !== null && cell !== undefined ? String(cell) : '-'}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Column Information */}
      {fileInfo.column_info && (
        <div className="card">
          <div className="flex items-center space-x-3 mb-4">
            <div className="p-2 bg-primary-100 rounded-lg">
              <BarChart3 className="h-5 w-5 text-primary-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900">Column Analysis</h3>
          </div>
          
          <div className="grid gap-4">
            {Object.entries(fileInfo.column_info).map(([column, info]) => (
              <div key={column} className="border border-gray-200 rounded-lg p-4">
                <h4 className="font-medium text-gray-900 mb-2">{column}</h4>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-sm">
                  <div>
                    <span className="text-gray-600">Type:</span>
                    <span className="ml-1 font-medium">{info.dtype}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Non-null:</span>
                    <span className="ml-1 font-medium">{info.non_null_count}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Null:</span>
                    <span className="ml-1 font-medium">{info.null_count}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Unique:</span>
                    <span className="ml-1 font-medium">{info.unique_count}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default DataPreview;