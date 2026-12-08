import { fileURLToPath } from 'node:url';

export default {
  framework: { name: '@storybook/html-vite', options: {} },
  stories: ['../stories/**/*.stories.js'],
  async viteFinal(config) {
    const root = fileURLToPath(new URL('../..', import.meta.url));
    config.server = { ...config.server, fs: { ...config.server?.fs, allow: [root] } };
    return config;
  },
};
