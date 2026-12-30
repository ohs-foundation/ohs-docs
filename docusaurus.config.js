const { execFileSync } = require("node:child_process");

const isNetlify =
  process.env.NETLIFY === "true" || process.env.NETLIFY === "1";

function getSiteLastUpdatedAt() {
  try {
    const iso = execFileSync("git", ["log", "-1", "--format=%cI"], {
      cwd: __dirname,
      encoding: "utf8",
      stdio: ["ignore", "pipe", "ignore"],
    }).trim();
    if (iso && !Number.isNaN(Date.parse(iso))) {
      return new Date(iso).toISOString();
    }
  } catch {
    // Fall back to build time when git metadata is unavailable.
  }
  return new Date().toISOString();
}

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: "Open Health Stack",
  tagline: "Evaluate, assemble, and adapt the OHS Player reference toolkit",
  favicon: "assets/favicon.svg",
  url: isNetlify
    ? (process.env.URL || "https://docs.ohs.foundation").replace(/\/+$/, "")
    : "https://ohs-foundation.github.io",
  baseUrl: isNetlify ? "/" : "/ohs-docs/",
  trailingSlash: true,
  organizationName: "ohs-foundation",
  projectName: "ohs-docs",
  customFields: {
    siteLastUpdatedAt: getSiteLastUpdatedAt(),
  },
  onBrokenLinks: "throw",
  onBrokenAnchors: "ignore",
  markdown: { hooks: { onBrokenMarkdownLinks: "throw" } },
  i18n: { defaultLocale: "en", locales: ["en"] },
  presets: [
    [
      "classic",
      {
        docs: {
          path: "docs",
          routeBasePath: "/",
          sidebarPath: "./sidebars.js",
          editUrl: undefined,
          showLastUpdateAuthor: false,
          showLastUpdateTime: true,
        },
        blog: false,
        theme: { customCss: "./src/css/custom.css" },
      },
    ],
  ],
  plugins: [
    [
      "@docusaurus/plugin-client-redirects",
      {
        // This site previously published an OHS ecosystem catalogue under
        // /docs/. That catalogue is owned by the Foundation projects page, so
        // those paths now route to the landing page, which states the site's
        // scope and links to the catalogue. Keep an entry for every path that
        // has ever been published here.
        redirects: [
          { from: "/docs", to: "/" },
          { from: "/docs/ohs-player", to: "/" },
          { from: "/docs/contributing", to: "/resources/" },
          { from: "/docs/android-fhir-sdk", to: "/fhir-foundations/android-fhir/" },
          { from: "/docs/kmp-fhir-sdk", to: "/fhir-foundations/kmp-fhir-sdk/" },
          { from: "/docs/fhir-app-examples", to: "/" },
          { from: "/docs/fhir-data-pipes", to: "/fhir-foundations/fhir-data-pipes/" },
          { from: "/docs/fhir-gateway", to: "/fhir-foundations/info-gateway/" },
          { from: "/docs/kotlin-fhir", to: "/fhir-foundations/kotlin-fhir/" },

          // The Player concept pages moved under /ohs-player/ when the site was
          // reorganised around the Foundation's pillars. These paths were
          // published, so they keep resolving.
          { from: "/concepts/what-ohs-player-is", to: "/ohs-player/" },
          { from: "/concepts/architecture", to: "/ohs-player/architecture/" },
          { from: "/concepts/configuration-ig", to: "/ohs-player/configuration-ig/" },
          { from: "/concepts/configuration-model", to: "/ohs-player/configuration-model/" },
          { from: "/concepts/what-you-can-do-today", to: "/ohs-player/what-you-can-do-today/" },
          // Merged into the architecture page rather than moved.
          { from: "/concepts/how-player-uses-ohs-components", to: "/ohs-player/architecture/" },

          // Replaced by the Kotlin FHIR Engine codelab, which has a starter project.
          { from: "/tutorials-and-codelabs/multiplatform-client", to: "/tutorials-and-codelabs/engine/" },
          // Replaced by the Kotlin FHIR Data Capture codelab.
          { from: "/tutorials-and-codelabs/sdc-questionnaires", to: "/tutorials-and-codelabs/data-capture/" },
        ],
      },
    ],
  ],
  themes: [
    [
      "@easyops-cn/docusaurus-search-local",
      {
        hashed: true,
        language: ["en"],
        indexDocs: true,
        indexBlog: false,
        docsRouteBasePath: "/",
        searchResultLimits: 8,
      },
    ],
  ],
  themeConfig: {
    navbar: {
      title: "Open Health Stack",
      logo: { alt: "Open Health Stack", src: "assets/favicon.svg", href: "https://ohs.foundation" },
      items: [
        { to: "/", label: "Home", position: "left" },
        { to: "/why-ohs/", label: "About", position: "left" },
        { to: "/learn/", label: "Learn", position: "left" },
        { to: "/get-started/", label: "Build", position: "left" },
        {
          to: "/overview/solutions-and-pathways/",
          label: "Pathways",
          position: "left",
        },
        {
          href: "pathname:///blueprints/",
          label: "Blueprints",
          position: "left",
        },
        {
          to: "/resources/",
          label: "Community",
          position: "left",
        },
        {
          href: "https://github.com/ohs-foundation",
          label: "GitHub",
          position: "right",
        },
      ],
    },
    footer: {
      style: "dark",
      copyright: "Open Health Stack documentation.",
    },
    docs: {
      sidebar: {
        hideable: false,
        autoCollapseCategories: true,
      },
    },
  },
};

module.exports = config;
