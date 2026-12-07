// Allure 3 settings: `npm run report` turns reports/allure-results into one HTML file.
export default {
  name: "Mobile tests · WebdriverIO + Appium (Android)",
  output: "reports/allure-report",
  plugins: {
    awesome: {
      options: { singleFile: true, reportLanguage: "en" },
    },
  },
};
