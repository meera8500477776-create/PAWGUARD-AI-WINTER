const {defineConfig}=require('@playwright/test');
module.exports=defineConfig({testDir:'./e2e',use:{video:'on',trace:'retain-on-failure',screenshot:'only-on-failure'}});
