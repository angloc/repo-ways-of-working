# Delivered pages

Read before adding or changing pages, styles or browser code, or the tests for them. A repository installs this add-on only where the repository delivers a site or runs code in a browser. The JavaScript profile (`policy/javascript.md`) still governs the JavaScript.

A browser is a delivered interface (`POLICY.md` section 5). Test delivered pages in a real browser, against the packaged site in `dist/`.

- **Lint.** `html-validate` for HTML and Stylelint for CSS, both pinned, run in `lint`.
- **Test.** Playwright Test, with a timeout of 60 seconds for each test, against the packaged site. Each test uses a fresh browser context. The supported browsers are Playwright projects, and the `platforms` concept lists them. A browser that CI cannot run follows `policy/pull-request.md`.
- **Accessibility.** Check each page with axe-core through Playwright. Test keyboard operation and focus order of each interactive component. The checks find only some problems, so a reviewer judges whether the tests cover the interactive behaviour.
- **Skipped tests.** The Playwright JSON report lists skipped and `fixme` tests. A skipped test, a `fixme` test or a run that finds no tests fails the run. `forbidOnly` is on.
- **Coverage.** Code that runs only in a browser is outside the coverage floor of `POLICY.md` section 5. Keep that code thin: put logic in modules that run under Node, where the JavaScript profile measures the logic. Each public behaviour of browser-only code has a Playwright test.
- **Install.** `install` installs the browsers and the system packages for the locked Playwright version. CI caches the browser download by Playwright version.
- **Version.** `package` supplies the application version to the page, to each worker and to each Wasm module, so that all of them report the same value.
