import React from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { HiUpload, HiVideoCamera, HiChartBar } from 'react-icons/hi';

const features = [
  {
    name: 'Upload Egocentric Videos',
    description:
      'Upload first-person perspective videos showing craft techniques and processes for analysis.',
    icon: HiUpload,
    href: '/upload',
  },
  {
    name: 'AI-Powered Analysis',
    description:
      'Automatically detect hands, objects, and analyze motion patterns using computer vision.',
    icon: HiVideoCamera,
    href: '/analysis',
  },
  {
    name: 'Interactive Visualization',
    description:
      'Create visual annotations highlighting key motion qualities and techniques for learning.',
    icon: HiChartBar,
    href: '/visualization',
  },
];

export default function Home() {
  return (
    <div className="py-12">
      {/* Hero Section */}
      <div className="text-center">
        <h1 className="text-4xl tracking-tight font-extrabold text-gray-900 sm:text-5xl md:text-6xl">
          <span className="block">Video Analysis for</span>
          <span className="block text-primary-600">Craft Education</span>
        </h1>
        <p className="mt-3 max-w-md mx-auto text-base text-gray-500 sm:text-lg md:mt-5 md:text-xl md:max-w-3xl">
          AugMentor transforms egocentric videos into powerful learning tools by
          automatically analyzing hand gestures, motion, and tool usage in craft
          professions.
        </p>
        <div className="mt-5 max-w-md mx-auto sm:flex sm:justify-center md:mt-8">
          <div className="rounded-md shadow">
            <Link
              href="/upload"
              className="w-full flex items-center justify-center px-8 py-3 border border-transparent text-base font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 md:py-4 md:text-lg md:px-10"
            >
              Get Started
            </Link>
          </div>
          <div className="mt-3 rounded-md shadow sm:mt-0 sm:ml-3">
            <Link
              href="#how-it-works"
              className="w-full flex items-center justify-center px-8 py-3 border border-transparent text-base font-medium rounded-md text-primary-600 bg-white hover:bg-gray-50 md:py-4 md:text-lg md:px-10"
            >
              Learn More
            </Link>
          </div>
        </div>
      </div>

      {/* How It Works Section */}
      <div id="how-it-works" className="mt-24">
        <div className="text-center">
          <h2 className="text-3xl font-extrabold tracking-tight text-gray-900 sm:text-4xl">
            How AugMentor Works
          </h2>
          <p className="mt-4 max-w-2xl mx-auto text-xl text-gray-500">
            Our platform combines computer vision with educational design to create
            effective learning materials.
          </p>
        </div>

        <div className="mt-10">
          <div className="space-y-10 md:space-y-0 md:grid md:grid-cols-3 md:gap-x-8 md:gap-y-10">
            {features.map((feature) => (
              <div key={feature.name} className="card hover:shadow-lg transition-shadow duration-300">
                <div>
                  <div className="flex items-center justify-center h-12 w-12 rounded-md bg-primary-500 text-white">
                    <feature.icon className="h-6 w-6" aria-hidden="true" />
                  </div>
                  <div className="mt-5">
                    <h3 className="text-lg font-medium text-gray-900">{feature.name}</h3>
                    <p className="mt-2 text-base text-gray-500">{feature.description}</p>
                  </div>
                  <div className="mt-4">
                    <Link 
                      href={feature.href} 
                      className="text-primary-600 hover:text-primary-500 font-medium"
                    >
                      Learn more &rarr;
                    </Link>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Demo Video Section */}
      <div className="mt-24">
        <div className="text-center">
          <h2 className="text-3xl font-extrabold tracking-tight text-gray-900 sm:text-4xl">
            See It In Action
          </h2>
          <p className="mt-4 max-w-2xl mx-auto text-xl text-gray-500">
            Watch how AugMentor analyzes and augments videos to highlight motion qualities.
          </p>
        </div>
        <div className="mt-10 mx-auto max-w-4xl aspect-w-16 aspect-h-9 bg-gray-200 rounded-lg overflow-hidden shadow-lg">
          {/* Placeholder for video - replace with actual video player in production */}
          <div className="flex items-center justify-center h-full">
            <p className="text-gray-500">Demo video will be displayed here</p>
          </div>
        </div>
      </div>
    </div>
  );
} 