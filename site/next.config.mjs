import { createMDX } from 'fumadocs-mdx/next';

const withMDX = createMDX();

// GitHub Pages sert le site sous /skills : NEXT_PUBLIC_BASE_PATH=/skills au build de la CI.
const basePath = process.env.NEXT_PUBLIC_BASE_PATH || undefined;

/** @type {import('next').NextConfig} */
const config = {
  output: 'export',
  basePath,
  trailingSlash: true,
  images: { unoptimized: true },
  reactStrictMode: true,
};

export default withMDX(config);
