/* ==========================================================================
   Various functions that we want to use within the template
   ========================================================================== */

/*jslint es6 */
'use strict';

// Constants for CDNs
const PLOTLY_URL = "https://cdn.jsdelivr.net/npm/plotly.js@3.6.0/dist/plotly.min.js";
const MERMAID_URL = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";

// Detect OS/browser preference
const browserPref = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;

function readPreference(key) {
  try {
    return window.localStorage.getItem(key);
  } catch (error) {
    return null;
  }
}

function writePreference(key, value) {
  try {
    window.localStorage.setItem(key, value);
    return true;
  } catch (error) {
    return false;
  }
}

function updateThemeControl(isDark) {
  const button = document.querySelector("#theme-toggle button");
  if (!button) return;
  button.setAttribute("aria-label", isDark ? "Switch to light mode" : "Switch to dark mode");
  button.setAttribute("aria-pressed", String(isDark));
}

// Determine the computed theme, which can be "dark" or "light".
function determineComputedTheme() {
  // Determine the expected state of the theme toggle, which can be "dark", "light", or default "system"
  let themeSetting = readPreference("theme");
  themeSetting = (themeSetting != "dark" && themeSetting != "light" && themeSetting != "system") ? "system" : themeSetting;

  // Return the setting if set, or use the browser preference
  if (themeSetting != "system") {
    return themeSetting;
  }
  return browserPref ? "dark" : "light";
}

// Set the theme on page load or when explicitly called
function setTheme(theme) {
  const storedTheme = readPreference("theme");
  const explicitTheme = theme === "dark" || theme === "light";
  const storedThemeIsExplicit = storedTheme === "dark" || storedTheme === "light";
  const use_theme = explicitTheme ? theme :
    (storedThemeIsExplicit ? storedTheme :
      ($("html").attr("data-theme") === "dark" || browserPref ? "dark" : "light"));

  if (use_theme === "dark") {
    $("html").attr("data-theme", "dark");
    document.documentElement.style.colorScheme = "dark";
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", "#202a30");
    updateThemeControl(true);
  } else if (use_theme === "light") {
    $("html").removeAttr("data-theme");
    document.documentElement.style.colorScheme = "light";
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", "#f2f5f6");
    updateThemeControl(false);
  }
}

// Toggle the theme manually
function toggleTheme() {
  const current_theme = $("html").attr("data-theme");
  const new_theme = current_theme === "dark" ? "light" : "dark";
  writePreference("theme", new_theme);
  setTheme(new_theme);
  redrawPlotly();
}

// Defer the loading of Mermaid to only if there is a field on the page to be rendered
let mermaidElements = document.querySelectorAll("pre>code.language-mermaid");
if (mermaidElements.length > 0) {
  document.addEventListener("readystatechange", function() {
    // Append the Mermaid module to the DOM
    const moduleScript = document.createElement('script');
    moduleScript.type = 'module';
    moduleScript.textContent = `
      import mermaid from '${MERMAID_URL}';
      mermaid.initialize({startOnLoad:true, theme:'default'});
      await mermaid.run({querySelector:'code.language-mermaid'});
    `;
    document.body.appendChild(moduleScript);
  });
}

/* ==========================================================================
   Plotly integration script so that Markdown codeblocks will be rendered
   ========================================================================== */

// Read the Plotly data from the code block, hide it, and render the chart as new node. This allows for the
// JSON data to be retrieve when the theme is switched. The listener should only be added if the data is
// actually present on the page.
//
// NOTE that plotlyDarkLayout and plotlyLightLayout will be exposed in the minimized file
let plotlyElements = document.querySelectorAll("pre>code.language-plotly");
if (plotlyElements.length > 0) {
  document.addEventListener("readystatechange", function() {
    // Return if not ready
    if (document.readyState !== "complete") {
      return;
    }

    // Prepare to load Plotly from the CDN
    const script = document.createElement('script');
    script.src = PLOTLY_URL;
    script.async = true;

    // Once loaded, update the page elements to work with it
    script.onload = function() {
      plotlyElements.forEach(function(elem) {
        // Parse the Plotly JSON data and hide it
        let jsonData = JSON.parse(elem.textContent);
        elem.parentElement.classList.add("hidden");

        // Add the Plotly node
        let chartElement = document.createElement("div");
        elem.parentElement.after(chartElement);

        // Set the theme for the plot and render it
        const theme = (determineComputedTheme() === "dark") ? plotlyDarkLayout : plotlyLightLayout;
        if (jsonData.layout) {
          jsonData.layout.template = (jsonData.layout.template) ? { ...theme, ...jsonData.layout.template } : theme;
        } else {
          jsonData.layout = { template: theme };
        }
        Plotly.react(chartElement, jsonData.data, jsonData.layout);
      });
    }

    // Add the script to the document
    document.head.appendChild(script);
  });
}

function redrawPlotly() {
  plotlyElements.forEach(function(elem) {
    // Parse the Plotly JSON data
    let jsonData = JSON.parse(elem.textContent);

    // Get the Plotly node
    let chartElement = $(elem).parent().next().get(0);

    // Set the theme for the plot and render it
    const theme = (determineComputedTheme() === "dark") ? plotlyDarkLayout : plotlyLightLayout;
    if (jsonData.layout) {
      jsonData.layout.template = (jsonData.layout.template) ? { ...theme, ...jsonData.layout.template } : theme;
    } else {
      jsonData.layout = { template: theme };
    }
    Plotly.react(chartElement, jsonData.data, jsonData.layout);
  });
}

/* ==========================================================================
   Actions that should occur when the page has been fully loaded
   ========================================================================== */

$(document).ready(function () {
  // SCSS SETTINGS - These should be the same as the settings in the relevant files
  const scssLarge = 925;          // pixels, from /_sass/_themes.scss

  // If the user hasn't chosen a theme, follow the OS preference
  setTheme();
  const colorScheme = window.matchMedia('(prefers-color-scheme: dark)');
  const onColorSchemeChange = (e) => {
    if (!readPreference("theme") || readPreference("theme") === "system") {
      setTheme(e.matches ? "dark" : "light");
    }
  };
  if (colorScheme.addEventListener) {
    colorScheme.addEventListener("change", onColorSchemeChange);
  } else if (colorScheme.addListener) {
    colorScheme.addListener(onColorSchemeChange);
  }

  // Enable the theme toggle
  $('#theme-toggle').on('click', toggleTheme);

  // Restore and toggle the author's profile sidebar preference.
  const profileSidebarToggle = document.getElementById("profile-sidebar-toggle");
  if (profileSidebarToggle) {
    const sidebarButton = profileSidebarToggle.querySelector("button");
    let sidebarCollapsed = document.documentElement.classList.contains("profile-sidebar-collapsed");

    function updateSidebarToggle() {
      document.documentElement.classList.toggle("profile-sidebar-collapsed", sidebarCollapsed);
      sidebarButton.setAttribute("aria-expanded", String(!sidebarCollapsed));
      sidebarButton.setAttribute("aria-label", sidebarCollapsed ? "Show profile sidebar" : "Hide profile sidebar");
    }

    updateSidebarToggle();
    sidebarButton.addEventListener("click", function () {
      sidebarCollapsed = !sidebarCollapsed;
      updateSidebarToggle();
      writePreference("profile-sidebar-collapsed", String(sidebarCollapsed));
    });
  }

  // Follow menu drop down
  $(".author__urls-wrapper button").on("click", function () {
    const followButton = $(this);
    const open = !followButton.hasClass("open");
    followButton.toggleClass("open", open);
    followButton.attr("aria-expanded", String(open));
    followButton.closest(".author__urls-wrapper").find(".author__urls").toggleClass("open", open);
  });

  // Close the mobile Follow dropdown when resizing into the desktop profile.
  jQuery(window).on('resize', function () {
    if ($(window).width() >= scssLarge) {
      $(".author__urls-wrapper button").removeClass("open").attr("aria-expanded", "false");
      $(".author__urls").removeClass("open");
    }
  });

});
