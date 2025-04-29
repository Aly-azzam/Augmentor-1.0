import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Link from 'next/link';
import { HiPlay, HiChartBar, HiRefresh, HiCheck } from 'react-icons/hi';
import VideoPlayer from '@/components/VideoPlayer';
import { videoApi, analysisApi } from '@/lib/api';

type Analyzer = 'hand' | 'object' | 'motion' | 'all';

interface AnalyzerOption {
  id: Analyzer;
  name: string;
  description: string;
  icon: React.ComponentType;
}

const analyzerOptions: AnalyzerOption[] = [
  {
    id: 'hand',
    name: 'Hand Analysis',
    description: 'Detect hand positions, gestures, and movement patterns',
    icon: HiPlay,
  },
  {
    id: 'object',
    name: 'Object Detection',
    description: 'Identify tools, materials, and other objects used in the craft process',
    icon: HiPlay,
  },
  {
    id: 'motion',
    name: 'Motion Analysis',
    description: 'Analyze motion qualities, trajectories, and technical gestures',
    icon: HiChartBar,
  },
  {
    id: 'all',
    name: 'Complete Analysis',
    description: 'Run all analyzers for comprehensive results',
    icon: HiCheck,
  },
];

const Analysis: React.FC = () => {
  const router = useRouter();
  const { video: videoId } = router.query as { video?: string };
  
  const [videoInfo, setVideoInfo] = useState<any>(null);
  const [selectedAnalyzers, setSelectedAnalyzers] = useState<Analyzer[]>(['all']);
  const [analysisStatus, setAnalysisStatus] = useState<string>('idle'); // idle, running, completed, error
  const [analysisId, setAnalysisId] = useState<string | null>(null);
  const [analysisProgress, setAnalysisProgress] = useState<number>(0);
  const [analysisResults, setAnalysisResults] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  // Fetch video info when video ID is available
  useEffect(() => {
    if (!videoId) return;
    
    const fetchVideoInfo = async () => {
      try {
        const info = await videoApi.getVideoInfo(videoId);
        setVideoInfo(info);
      } catch (err) {
        console.error('Error fetching video info:', err);
        setError('Failed to load video information. Please try again.');
      }
    };
    
    fetchVideoInfo();
  }, [videoId]);

  // Poll for analysis status
  useEffect(() => {
    if (!analysisId || analysisStatus !== 'running') return;
    
    const pollStatus = setInterval(async () => {
      try {
        const status = await analysisApi.getAnalysisStatus(analysisId);
        setAnalysisProgress(status.progress * 100);
        
        if (status.status === 'completed') {
          setAnalysisStatus('completed');
          setAnalysisResults(status.results);
          clearInterval(pollStatus);
        } else if (status.status === 'failed') {
          setAnalysisStatus('error');
          setError('Analysis failed. Please try again.');
          clearInterval(pollStatus);
        }
      } catch (err) {
        console.error('Error polling analysis status:', err);
        setAnalysisStatus('error');
        setError('Failed to get analysis status. Please try again.');
        clearInterval(pollStatus);
      }
    }, 2000);
    
    return () => clearInterval(pollStatus);
  }, [analysisId, analysisStatus]);

  // Toggle analyzer selection
  const toggleAnalyzer = (analyzer: Analyzer) => {
    if (analyzer === 'all') {
      setSelectedAnalyzers(['all']);
      return;
    }
    
    setSelectedAnalyzers((prev) => {
      // Remove 'all' if it's selected
      const filtered = prev.filter(a => a !== 'all');
      
      // Toggle the selected analyzer
      if (filtered.includes(analyzer)) {
        return filtered.filter(a => a !== analyzer);
      } else {
        return [...filtered, analyzer];
      }
    });
  };

  // Start analysis
  const startAnalysis = async () => {
    if (!videoId) return;
    
    try {
      setAnalysisStatus('running');
      setAnalysisProgress(0);
      setError(null);
      
      const response = await analysisApi.startAnalysis(videoId, selectedAnalyzers);
      setAnalysisId(response.analysis_id);
    } catch (err) {
      console.error('Error starting analysis:', err);
      setAnalysisStatus('error');
      setError('Failed to start analysis. Please try again.');
    }
  };

  // Proceed to visualization
  const proceedToVisualization = () => {
    if (!analysisId) return;
    router.push(`/visualization?analysis=${analysisId}`);
  };

  if (!videoId) {
    return (
      <div className="py-6">
        <div className="max-w-3xl mx-auto text-center">
          <h1 className="text-3xl font-bold text-gray-900">No Video Selected</h1>
          <p className="mt-2 text-gray-500">Please upload a video first.</p>
          <Link 
            href="/upload" 
            className="mt-4 inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary-600 hover:bg-primary-700"
          >
            Go to Upload
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="py-6">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900">Video Analysis</h1>
        <p className="mt-2 text-sm text-gray-500">
          Select analysis options and process your video to detect motion patterns, hand positions, and objects.
        </p>

        <div className="mt-6 grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Video Preview Section */}
          <div className="lg:col-span-2">
            <div className="card">
              <h2 className="text-xl font-semibold mb-4">Video Preview</h2>
              
              {videoInfo ? (
                <div className="rounded-lg overflow-hidden bg-black">
                  <VideoPlayer 
                    src={videoInfo.url}
                    controls={true}
                    autoplay={false}
                  />
                </div>
              ) : (
                <div className="rounded-lg bg-gray-100 aspect-video flex items-center justify-center">
                  <p className="text-gray-500">Loading video...</p>
                </div>
              )}
              
              {videoInfo && (
                <div className="mt-4 text-sm text-gray-500">
                  <p>Filename: {videoInfo.file_id}</p>
                  <p>Size: {Math.round(videoInfo.file_size / 1024 / 1024 * 100) / 100} MB</p>
                </div>
              )}
            </div>
          </div>

          {/* Analysis Options Section */}
          <div className="lg:col-span-1">
            <div className="card">
              <h2 className="text-xl font-semibold mb-4">Analysis Options</h2>
              
              <div className="space-y-3">
                {analyzerOptions.map((option) => (
                  <div 
                    key={option.id} 
                    className={`border rounded-lg p-3 cursor-pointer transition-colors ${
                      selectedAnalyzers.includes(option.id) 
                        ? 'border-primary-500 bg-primary-50' 
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                    onClick={() => analysisStatus === 'idle' && toggleAnalyzer(option.id)}
                  >
                    <div className="flex items-start">
                      <div className="flex-shrink-0 mt-0.5">
                        <div className={`p-1 rounded-md ${
                          selectedAnalyzers.includes(option.id) ? 'bg-primary-500 text-white' : 'bg-gray-100'
                        }`}>
                          <option.icon className="h-4 w-4" />
                        </div>
                      </div>
                      <div className="ml-3">
                        <h3 className="text-sm font-medium text-gray-900">{option.name}</h3>
                        <p className="text-xs text-gray-500">{option.description}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {error && (
                <div className="mt-4 p-3 bg-red-50 text-red-500 rounded-md text-sm">
                  {error}
                </div>
              )}
              
              <div className="mt-6">
                {analysisStatus === 'idle' && (
                  <button
                    type="button"
                    className="w-full btn-primary"
                    onClick={startAnalysis}
                    disabled={!videoInfo || selectedAnalyzers.length === 0}
                  >
                    Start Analysis
                  </button>
                )}
                
                {analysisStatus === 'running' && (
                  <div>
                    <div className="flex justify-between mb-2">
                      <span className="text-sm font-medium text-primary-700">Analyzing...</span>
                      <span className="text-sm font-medium text-primary-700">{Math.round(analysisProgress)}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2.5">
                      <div
                        className="bg-primary-600 h-2.5 rounded-full transition-all duration-300"
                        style={{ width: `${analysisProgress}%` }}
                      ></div>
                    </div>
                  </div>
                )}
                
                {analysisStatus === 'completed' && (
                  <div className="space-y-3">
                    <div className="p-3 bg-green-50 text-green-600 rounded-md text-sm flex items-center">
                      <HiCheck className="h-5 w-5 mr-2" />
                      Analysis completed successfully!
                    </div>
                    <button
                      type="button"
                      className="w-full btn-primary"
                      onClick={proceedToVisualization}
                    >
                      Proceed to Visualization
                    </button>
                  </div>
                )}
                
                {analysisStatus === 'error' && (
                  <button
                    type="button"
                    className="w-full btn-outline flex items-center justify-center"
                    onClick={() => setAnalysisStatus('idle')}
                  >
                    <HiRefresh className="h-5 w-5 mr-1" />
                    Retry Analysis
                  </button>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analysis; 