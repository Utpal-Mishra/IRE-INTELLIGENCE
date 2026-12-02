import { defineConfig } from '@playwright/test';
export default defineConfig({
 testDir: './tests',
 testMatch: '**/*.spec.mjs',
 use:{browserName:'chromium',headless:true,screenshot:'only-on-failure',trace:'retain-on-failure'},
 webServer:{command:'python -m http.server 8000 --bind 127.0.0.1',url:'http://127.0.0.1:8000/',reuseExistingServer:false,timeout:30000},
 reporter:'list'
});
