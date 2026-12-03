import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.yourcompany.jarvis',
  appName: 'Jarvis',
  webDir: '../hermes_cli/web_dist',
  server: {
    url: 'http://127.0.0.1:9119',
    cleartext: true
  }
};

export default config;
