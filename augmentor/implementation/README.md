# AugMentor - Video Analysis for Craft Education

AugMentor is a web-based platform that transforms egocentric videos into powerful learning tools by automatically analyzing hand gestures, motion, and tool usage in craft professions.

## Project Overview

AugMentor leverages computer vision and machine learning to analyze videos of craft professionals, extract meaningful motion data, and generate visual annotations that highlight key aspects of the craft techniques. This helps learners better understand the tacit knowledge embedded in expert movements.

### Key Features

- **Video Upload**: Upload first-person perspective videos showing craft techniques and processes
- **AI-Powered Analysis**: Automatically detect hands, objects, and analyze motion patterns
- **Interactive Visualization**: Create visual annotations highlighting key motion qualities
- **Educational Narrative**: Structure visualizations into pedagogical stories

## Architecture

AugMentor is built with a modern tech stack that separates frontend and backend concerns:

### Backend (Python/FastAPI)

- **Data Extraction**: Computer vision pipeline to extract motion data
- **Analysis**: Calculate motion metrics like velocity, fluidity, etc.
- **API**: RESTful endpoints for video processing and visualization

### Frontend (Next.js/React)

- **User Interface**: Clean, intuitive interface for video upload, analysis, and visualization
- **Interactive Timeline**: Frame-accurate annotations and visualization controls
- **Visualization Engine**: Renders overlays, trajectories, and educational cues

## Technical Implementation

### Computer Vision Pipeline

1. **Hand Detection**: Using MediaPipe Hands for precise finger landmarks
2. **Object Detection**: Identifying tools and materials used in the craft
3. **Motion Analysis**: Tracking motion qualities through optical flow algorithms
4. **Metric Calculation**: Computing fluidity, speed, jerk, and motion patterns

### Visualization Techniques

- **Motion Trails**: Visualize the trajectory of movements
- **Heat Maps**: Show areas of intense activity
- **Speed Visualization**: Color-coded speed indicators
- **Gesture Highlights**: Emphasize specific technical gestures
- **Visual Annotations**: Add educational callouts at key moments

## Getting Started

### Prerequisites

- Python 3.8+
- Node.js 16+
- NPM or Yarn

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Install dependencies
pip install -r requirements.txt

# Run the FastAPI server
uvicorn main:app --reload
```

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run the development server
npm run dev
```

## Usage

1. Upload an egocentric video through the web interface
2. Select analysis options (hand tracking, object detection, motion analysis)
3. View the analysis results with interactive visualizations
4. Create and customize visual annotations
5. Export the augmented video for educational purposes

## Future Improvements

- **Automated Gesture Recognition**: Identifying specific craft techniques
- **Cross-craft Analysis**: Compare motion patterns across different crafts
- **Mobile App**: On-device analysis for real-time feedback
- **Collaborative Annotation**: Allow experts to add insights to visualizations

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgements

This project is inspired by research in the fields of embodied cognition, tacit knowledge transfer, and computer vision-based motion analysis. 