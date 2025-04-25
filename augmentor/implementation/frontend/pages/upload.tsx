import React, { useState, useCallback, useRef } from 'react';
import { useRouter } from 'next/router';
import Link from 'next/link';
import { HiUpload, HiDocumentAdd, HiExclamation } from 'react-icons/hi';
import { videoApi } from '@/lib/api';

const Upload: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [dragActive, setDragActive] = useState<boolean>(false);
  const [uploading, setUploading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [progress, setProgress] = useState<number>(0);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();

  // Handle drag events
  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  }, []);

  // Handle drop event
  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const droppedFile = e.dataTransfer.files[0];
      validateAndSetFile(droppedFile);
    }
  }, []);

  // Handle file input change
  const handleChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      validateAndSetFile(e.target.files[0]);
    }
  }, []);

  // Validate the file is a supported video format
  const validateAndSetFile = (file: File) => {
    setError(null);
    
    // Check file type
    const supportedFormats = ['video/mp4', 'video/webm', 'video/avi', 'video/mov', 'video/quicktime'];
    if (!supportedFormats.includes(file.type)) {
      setError('Unsupported file format. Please upload MP4, WebM, AVI, or MOV files.');
      return;
    }
    
    // Check file size (limit to 100MB)
    const maxSize = 100 * 1024 * 1024; // 100MB in bytes
    if (file.size > maxSize) {
      setError('File too large. Maximum size is 100MB.');
      return;
    }
    
    setFile(file);
  };

  // Handle file upload
  const handleUpload = async () => {
    if (!file) return;
    
    try {
      setUploading(true);
      setProgress(10);
      
      // Simulate progress updates (in a real app, you'd get this from the upload request)
      const progressInterval = setInterval(() => {
        setProgress((prev) => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return 90;
          }
          return prev + 10;
        });
      }, 500);
      
      // Upload the file
      const result = await videoApi.uploadVideo(file);
      clearInterval(progressInterval);
      setProgress(100);
      
      // Navigate to the analysis page with the uploaded file ID
      router.push(`/analysis?video=${result.file_id}`);
    } catch (err) {
      console.error('Upload error:', err);
      setError('Failed to upload video. Please try again.');
      setUploading(false);
      setProgress(0);
    }
  };

  return (
    <div className="py-6">
      <div className="max-w-3xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900">Upload Video</h1>
        <p className="mt-2 text-sm text-gray-500">
          Upload egocentric videos of craft activities for analysis. Supported formats: MP4, WebM, AVI, MOV.
        </p>

        <div className="mt-6">
          <div
            className={`relative border-2 border-dashed rounded-lg p-12 text-center hover:bg-gray-50 transition-colors ${
              dragActive ? 'border-primary-500 bg-primary-50' : 'border-gray-300'
            }`}
            onDragEnter={handleDrag}
            onDragOver={handleDrag}
            onDragLeave={handleDrag}
            onDrop={handleDrop}
          >
            <input
              ref={fileInputRef}
              type="file"
              className="hidden"
              accept="video/mp4,video/webm,video/avi,video/mov,video/quicktime"
              onChange={handleChange}
            />
            
            <div className="space-y-2">
              <div className="mx-auto flex justify-center">
                {file ? (
                  <HiDocumentAdd className="h-12 w-12 text-primary-500" />
                ) : (
                  <HiUpload className="h-12 w-12 text-gray-400" />
                )}
              </div>
              <div className="text-sm text-gray-600">
                {file ? (
                  <p className="font-medium text-primary-600">{file.name}</p>
                ) : (
                  <p>
                    <span className="font-medium text-primary-600">Click to upload</span> or drag and drop
                  </p>
                )}
              </div>
              <p className="text-xs text-gray-500">
                MP4, WebM, AVI, MOV up to 100MB
              </p>
            </div>

            {!file && (
              <button
                type="button"
                className="mt-2 inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                onClick={() => fileInputRef.current?.click()}
              >
                Select Video
              </button>
            )}
          </div>

          {error && (
            <div className="mt-4 bg-red-50 border border-red-200 rounded-md p-4 flex items-start">
              <HiExclamation className="h-5 w-5 text-red-500 mt-0.5 mr-3" />
              <p className="text-sm text-red-500">{error}</p>
            </div>
          )}

          {file && !uploading && (
            <div className="mt-6 flex justify-between">
              <button
                type="button"
                className="inline-flex items-center px-3 py-2 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                onClick={() => setFile(null)}
              >
                Change Video
              </button>
              <button
                type="button"
                className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                onClick={handleUpload}
              >
                Upload & Continue
              </button>
            </div>
          )}

          {uploading && (
            <div className="mt-6">
              <div className="flex justify-between mb-1">
                <span className="text-sm font-medium text-primary-700">Uploading...</span>
                <span className="text-sm font-medium text-primary-700">{progress}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2.5">
                <div
                  className="bg-primary-600 h-2.5 rounded-full transition-all duration-300"
                  style={{ width: `${progress}%` }}
                ></div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Upload; 