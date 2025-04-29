import React, { useEffect, useRef } from 'react';
import videojs from 'video.js';
import 'video.js/dist/video-js.css';

interface VideoPlayerProps {
  src: string;
  poster?: string;
  controls?: boolean;
  autoplay?: boolean;
  width?: number | string;
  height?: number | string;
  onReady?: (player: any) => void;
  onTimeUpdate?: (currentTime: number) => void;
}

const VideoPlayer: React.FC<VideoPlayerProps> = ({
  src,
  poster,
  controls = true,
  autoplay = false,
  width = '100%',
  height = 'auto',
  onReady,
  onTimeUpdate
}) => {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const playerRef = useRef<any>(null);

  useEffect(() => {
    // Make sure Video.js player is only initialized once
    if (!playerRef.current) {
      const videoElement = videoRef.current;
      if (!videoElement) return;

      playerRef.current = videojs(videoElement, {
        controls,
        autoplay,
        preload: 'auto',
        fluid: true,
        responsive: true,
        sources: [{ src, type: 'video/mp4' }],
        poster,
      }, () => {
        // Player ready callback
        if (onReady) {
          onReady(playerRef.current);
        }
      });

      // Add time update event listener
      if (onTimeUpdate) {
        playerRef.current.on('timeupdate', () => {
          onTimeUpdate(playerRef.current.currentTime());
        });
      }
    } else {
      // If player exists, update source
      playerRef.current.src({ src, type: 'video/mp4' });
      if (poster) {
        playerRef.current.poster(poster);
      }
    }
  }, [src, poster, controls, autoplay, onReady, onTimeUpdate]);

  // Dispose the Video.js player when the component unmounts
  useEffect(() => {
    return () => {
      if (playerRef.current) {
        playerRef.current.dispose();
        playerRef.current = null;
      }
    };
  }, []);

  return (
    <div data-vjs-player>
      <video
        ref={videoRef}
        className="video-js vjs-big-play-centered"
        style={{ width, height }}
      />
    </div>
  );
};

export default VideoPlayer; 