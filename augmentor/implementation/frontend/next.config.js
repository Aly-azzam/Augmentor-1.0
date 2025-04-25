/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  images: {
    domains: ['localhost'],
  },
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: 'http://localhost:8000/api/:path*', // Proxy to Backend
      },
      {
        source: '/uploads/:path*',
        destination: 'http://localhost:8000/uploads/:path*', // Proxy to uploads
      },
      {
        source: '/visualizations/:path*',
        destination: 'http://localhost:8000/visualizations/:path*', // Proxy to visualizations
      },
    ];
  },
};

module.exports = nextConfig; 