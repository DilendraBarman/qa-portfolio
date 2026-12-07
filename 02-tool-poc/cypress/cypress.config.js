const { defineConfig } = require('cypress');

module.exports = defineConfig({
  // Two reporters: an HTML report (mochawesome) and JUnit XML for CI summaries
  reporter: 'cypress-multi-reporters',
  reporterOptions: {
    reporterEnabled: 'cypress-mochawesome-reporter, mocha-junit-reporter',
    cypressMochawesomeReporterReporterOptions: {
      reportDir: 'reports/cypress-report', // → reports/cypress-report/index.html
      reportPageTitle: 'Tool PoC · Cypress on Saucedemo',
      charts: true,
      embeddedScreenshots: true, // failure screenshots inside the HTML
      inlineAssets: true,        // one self-contained HTML file
      videoOnFailOnly: true,     // attach videos only to failed tests
      saveAllAttempts: false,
    },
    mochaJunitReporterReporterOptions: {
      mochaFile: 'reports/junit-[hash].xml',
    },
  },

  // Record video like the Playwright side, but keep it only for failing specs
  video: true,
  videoCompression: false,
  screenshotOnRunFailure: true,

  e2e: {
    baseUrl: 'https://www.saucedemo.com',
    viewportWidth: 1280,
    viewportHeight: 800,
    retries: { runMode: 1, openMode: 0 },
    setupNodeEvents(on, config) {
      require('cypress-mochawesome-reporter/plugin')(on);
      // Delete videos of specs that passed, to save time and space
      on('after:spec', (spec, results) => {
        const fs = require('node:fs');
        if (results && results.video && results.stats.failures === 0) {
          fs.rmSync(results.video, { force: true });
        }
      });
      return config;
    },
  },
});
