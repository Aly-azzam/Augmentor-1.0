import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Link from 'next/link';
import { HiChevronDown, HiPlus, HiCheck, HiDownload } from 'react-icons/hi';
import VideoPlayer from '@/components/VideoPlayer';
import { analysisApi, visualizationApi } from '@/lib/api';

interface VisualizationTemplate {
  id: string;
  name: string;
  description: string;
  parameters: Record<string, any>;
}

const Visualization: React.FC = () => {
  const router = useRouter();
  const { analysis: analysisId } = router.query as { analysis?: string };
  
  const [templates, setTemplates] = useState<VisualizationTemplate[]>([]);
  const [selectedTemplates, setSelectedTemplates] = useState<Record<string, any>>({});
  const [analysisResults, setAnalysisResults] = useState<any>(null);
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [visualizationId, setVisualizationId] = useState<string | null>(null);
  const [visualizationStatus, setVisualizationStatus] = useState<string>('idle'); // idle, running, completed, error
  const [visualizationProgress, setVisualizationProgress] = useState<number>(0);
  const [outputVideoUrl, setOutputVideoUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<string>('templates');

  // Fetch analysis results and templates when component mounts
  useEffect(() => {
    if (!analysisId) return;
    
    const fetchData = async () => {
      try {
        // Fetch analysis results
        const results = await analysisApi.getAnalysisResults(analysisId as string);
        setAnalysisResults(results);
        
        // Extract video ID from analysis ID
        const videoId = (analysisId as string).replace('analysis_', '');
        setVideoUrl(`/uploads/${videoId}`);
        
        // Fetch visualization templates
        const templatesData = await visualizationApi.getVisualizationTemplates();
        setTemplates(templatesData.templates || []);
      } catch (err) {
        console.error('Error fetching data:', err);
        setError('Failed to load analysis results or templates. Please try again.');
      }
    };
    
    fetchData();
  }, [analysisId]);

  // Poll for visualization status
  useEffect(() => {
    if (!visualizationId || visualizationStatus !== 'running') return;
    
    const pollStatus = setInterval(async () => {
      try {
        const status = await visualizationApi.getVisualizationStatus(visualizationId);
        setVisualizationProgress(status.progress * 100);
        
        if (status.status === 'completed') {
          setVisualizationStatus('completed');
          setOutputVideoUrl(status.output_video_url);
          clearInterval(pollStatus);
        } else if (status.status === 'failed') {
          setVisualizationStatus('error');
          setError('Visualization generation failed. Please try again.');
          clearInterval(pollStatus);
        }
      } catch (err) {
        console.error('Error polling visualization status:', err);
        setVisualizationStatus('error');
        setError('Failed to get visualization status. Please try again.');
        clearInterval(pollStatus);
      }
    }, 2000);
    
    return () => clearInterval(pollStatus);
  }, [visualizationId, visualizationStatus]);

  // Toggle template selection
  const toggleTemplate = (template: VisualizationTemplate) => {
    if (selectedTemplates[template.id]) {
      const { [template.id]: _, ...rest } = selectedTemplates;
      setSelectedTemplates(rest);
    } else {
      // Initialize with default parameter values
      const parameters: Record<string, any> = {};
      Object.entries(template.parameters).forEach(([key, config]) => {
        parameters[key] = config.default;
      });
      
      setSelectedTemplates({
        ...selectedTemplates,
        [template.id]: {
          templateId: template.id,
          parameters,
        },
      });
    }
  };

  // Update template parameter
  const updateParameter = (templateId: string, paramName: string, value: any) => {
    setSelectedTemplates({
      ...selectedTemplates,
      [templateId]: {
        ...selectedTemplates[templateId],
        parameters: {
          ...selectedTemplates[templateId].parameters,
          [paramName]: value,
        },
      },
    });
  };

  // Generate visualizations
  const generateVisualizations = async () => {
    if (!analysisId) return;
    
    try {
      setVisualizationStatus('running');
      setVisualizationProgress(0);
      setError(null);
      
      // Prepare visualization configs
      const visualizations = Object.values(selectedTemplates);
      
      // Generate visualizations
      const response = await visualizationApi.generateVisualization(analysisId as string, visualizations);
      setVisualizationId(response.visualization_id);
    } catch (err) {
      console.error('Error generating visualizations:', err);
      setVisualizationStatus('error');
      setError('Failed to generate visualizations. Please try again.');
    }
  };

  if (!analysisId) {
    return (
      <div className="py-6">
        <div className="max-w-3xl mx-auto text-center">
          <h1 className="text-3xl font-bold text-gray-900">No Analysis Selected</h1>
          <p className="mt-2 text-gray-500">Please analyze a video first.</p>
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
        <h1 className="text-3xl font-bold text-gray-900">Visualization</h1>
        <p className="mt-2 text-sm text-gray-500">
          Create visual annotations to highlight motion qualities and techniques in your video.
        </p>

        <div className="mt-6 flex flex-col lg:flex-row gap-6">
          {/* Main Content Area */}
          <div className="lg:w-2/3">
            <div className="card">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-semibold">Video Preview</h2>
                
                {visualizationStatus === 'completed' && (
                  <div className="flex space-x-2">
                    <a
                      href={outputVideoUrl || '#'}
                      download
                      className="inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
                    >
                      <HiDownload className="mr-1 h-4 w-4" />
                      Download
                    </a>
                  </div>
                )}
              </div>
              
              {visualizationStatus === 'completed' && outputVideoUrl ? (
                <div className="rounded-lg overflow-hidden bg-black">
                  <VideoPlayer 
                    src={outputVideoUrl}
                    controls={true}
                    autoplay={false}
                  />
                </div>
              ) : videoUrl ? (
                <div className="rounded-lg overflow-hidden bg-black">
                  <VideoPlayer 
                    src={videoUrl}
                    controls={true}
                    autoplay={false}
                  />
                </div>
              ) : (
                <div className="rounded-lg bg-gray-100 aspect-video flex items-center justify-center">
                  <p className="text-gray-500">Loading video...</p>
                </div>
              )}
              
              {/* Visualization Progress */}
              {visualizationStatus === 'running' && (
                <div className="mt-4">
                  <div className="flex justify-between mb-2">
                    <span className="text-sm font-medium text-primary-700">Generating visualizations...</span>
                    <span className="text-sm font-medium text-primary-700">{Math.round(visualizationProgress)}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2.5">
                    <div
                      className="bg-primary-600 h-2.5 rounded-full transition-all duration-300"
                      style={{ width: `${visualizationProgress}%` }}
                    ></div>
                  </div>
                </div>
              )}
              
              {visualizationStatus === 'completed' && (
                <div className="mt-4 p-3 bg-green-50 text-green-600 rounded-md text-sm flex items-center">
                  <HiCheck className="h-5 w-5 mr-2" />
                  Visualization generated successfully!
                </div>
              )}
              
              {error && (
                <div className="mt-4 p-3 bg-red-50 text-red-500 rounded-md text-sm">
                  {error}
                </div>
              )}
            </div>
          </div>

          {/* Sidebar - Template Selection */}
          <div className="lg:w-1/3">
            <div className="card">
              <div className="mb-4 border-b border-gray-200">
                <nav className="-mb-px flex space-x-6">
                  <button
                    className={`${
                      activeTab === 'templates'
                        ? 'border-primary-500 text-primary-600'
                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                    } whitespace-nowrap pb-3 font-medium text-sm border-b-2`}
                    onClick={() => setActiveTab('templates')}
                  >
                    Templates
                  </button>
                  <button
                    className={`${
                      activeTab === 'settings'
                        ? 'border-primary-500 text-primary-600'
                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                    } whitespace-nowrap pb-3 font-medium text-sm border-b-2`}
                    onClick={() => setActiveTab('settings')}
                  >
                    Settings
                  </button>
                </nav>
              </div>

              {activeTab === 'templates' && (
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Visualization Templates</h3>
                  <p className="text-sm text-gray-500 mb-4">
                    Select templates to create visual annotations for your video.
                  </p>
                  
                  <div className="space-y-3">
                    {templates.map((template) => (
                      <div 
                        key={template.id} 
                        className={`border rounded-lg transition-colors ${
                          selectedTemplates[template.id] 
                            ? 'border-primary-500 bg-primary-50' 
                            : 'border-gray-200 hover:border-gray-300'
                        }`}
                      >
                        <div 
                          className="p-3 cursor-pointer"
                          onClick={() => toggleTemplate(template)}
                        >
                          <div className="flex items-center justify-between">
                            <h4 className="text-sm font-medium text-gray-900">{template.name}</h4>
                            <input
                              type="checkbox"
                              checked={!!selectedTemplates[template.id]}
                              onChange={() => toggleTemplate(template)}
                              className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                            />
                          </div>
                          <p className="text-xs text-gray-500 mt-1">{template.description}</p>
                        </div>
                        
                        {selectedTemplates[template.id] && (
                          <div className="px-3 py-2 border-t border-gray-200 bg-gray-50 rounded-b-lg">
                            <h5 className="text-xs font-medium text-gray-700 mb-2">Parameters</h5>
                            <div className="space-y-2">
                              {Object.entries(template.parameters).map(([paramName, config]: [string, any]) => (
                                <div key={paramName} className="flex items-center justify-between">
                                  <label className="text-xs text-gray-600">{paramName}</label>
                                  {config.type === 'int' || config.type === 'float' ? (
                                    <input
                                      type="range"
                                      min={config.min}
                                      max={config.max}
                                      step={config.type === 'int' ? 1 : 0.1}
                                      value={selectedTemplates[template.id].parameters[paramName]}
                                      onChange={(e) => updateParameter(template.id, paramName, 
                                        config.type === 'int' ? parseInt(e.target.value) : parseFloat(e.target.value))}
                                      className="w-28"
                                    />
                                  ) : config.type === 'string' && config.options ? (
                                    <select
                                      value={selectedTemplates[template.id].parameters[paramName]}
                                      onChange={(e) => updateParameter(template.id, paramName, e.target.value)}
                                      className="text-xs border-gray-300 rounded-md"
                                    >
                                      {config.options.map((option: string) => (
                                        <option key={option} value={option}>
                                          {option}
                                        </option>
                                      ))}
                                    </select>
                                  ) : (
                                    <input
                                      type="text"
                                      value={selectedTemplates[template.id].parameters[paramName]}
                                      onChange={(e) => updateParameter(template.id, paramName, e.target.value)}
                                      className="text-xs border-gray-300 rounded-md w-28"
                                    />
                                  )}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {activeTab === 'settings' && (
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Visualization Settings</h3>
                  <p className="text-sm text-gray-500 mb-4">
                    Configure global settings for your visualizations.
                  </p>
                  
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Output Quality</label>
                      <select className="form-input">
                        <option>High (1080p)</option>
                        <option>Medium (720p)</option>
                        <option>Low (480p)</option>
                      </select>
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Playback Speed</label>
                      <select className="form-input">
                        <option>Normal (1x)</option>
                        <option>Slow (0.5x)</option>
                        <option>Very Slow (0.25x)</option>
                      </select>
                    </div>
                  </div>
                </div>
              )}

              <div className="mt-6">
                <button
                  type="button"
                  className="w-full btn-primary"
                  onClick={generateVisualizations}
                  disabled={visualizationStatus === 'running' || Object.keys(selectedTemplates).length === 0}
                >
                  {visualizationStatus === 'completed'
                    ? 'Regenerate Visualizations'
                    : 'Generate Visualizations'}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Visualization; 