// The LensPack site. It holds no text of its own: the pages are ../README.md, ../SPEC.md and
// ../PUBLISHING.md, and the catalogue is ../index.json. Edit those, never a copy here.
//
// Built from single plugins, not @docusaurus/preset-classic: the preset brings in Google
// Analytics, Tag Manager and Algolia, and nothing LensPack publishes may track anyone.
const fs = require('fs');
const path = require('path');

const repo = path.resolve(__dirname, '..');
const github = 'https://github.com/moiz-7/lenspack-spec';

// Moving to our own domain: change these two lines (PUBLISHING.md, "Hosting").
const url = 'https://moiz-7.github.io';
const baseUrl = '/lenspack-spec/';

// Relative links to anything that isn't a page (examples/, index.json) go to GitHub.
const linkFilesToGitHub = ({fileContent}) =>
  fileContent.replace(/\]\((?!https?:|mailto:|#|\/)([^)\s]+)\)/g, (link, target) =>
    /\.md(#|$)/.test(target) ? link : `](${github}/blob/main/${target})`);

function catalogue() {
  return {
    name: 'catalogue',
    async loadContent() {
      const read = (file) => JSON.parse(fs.readFileSync(path.join(repo, file), 'utf8'));
      const {baseURL, featured} = read('catalogue.json');
      // Files of ours are served by this site; a look hosted elsewhere keeps its own address.
      const local = (address) =>
        address?.startsWith(baseURL) ? baseUrl + address.slice(baseURL.length) : address;
      const rank = (id) => (featured.includes(id) ? featured.indexOf(id) : featured.length);
      return read('index.json')
        .packs.map(({id, name, author, summary, license, url: file, thumbnail}) => ({
          id, name, author, summary, license, file: local(file), thumbnail: local(thumbnail),
        }))
        .sort((a, b) => rank(a.id) - rank(b.id));
    },
    async contentLoaded({content, actions}) {
      actions.setGlobalData({looks: content});
    },
    getPathsToWatch: () => [path.join(repo, 'index.json'), path.join(repo, 'catalogue.json')],
    // The same paths the repository has, so this site can serve as the app's index host.
    async postBuild({outDir}) {
      for (const item of ['index.json', 'index.json.sig', 'dist', 'packs', 'examples', 'schema']) {
        const from = path.join(repo, item);
        if (fs.existsSync(from)) fs.cpSync(from, path.join(outDir, item), {recursive: true});
      }
    },
  };
}

module.exports = {
  title: 'LensPack',
  tagline: 'The open format for camera looks',
  url,
  baseUrl,
  trailingSlash: false,
  onBrokenLinks: 'throw',
  onBrokenAnchors: 'throw',
  markdown: {
    format: 'detect', // .md stays plain Markdown, exactly as GitHub shows it
    preprocessor: linkFilesToGitHub,
    hooks: {onBrokenMarkdownLinks: 'throw', onBrokenMarkdownImages: 'throw'},
  },
  plugins: [
    ['@docusaurus/plugin-content-docs', {
      path: '..',
      include: ['README.md', 'SPEC.md', 'PUBLISHING.md', 'LICENSE-*.md'],
      routeBasePath: '/',
      sidebarPath: './sidebars.js',
      editUrl: ({docPath}) => `${github}/edit/main/${docPath}`,
    }],
    '@docusaurus/plugin-content-pages',
    catalogue,
  ],
  themes: [['@docusaurus/theme-classic', {customCss: './src/css/custom.css'}]],
  themeConfig: {
    colorMode: {respectPrefersColorScheme: true},
    tableOfContents: {maxHeadingLevel: 3},
    navbar: {
      title: 'LensPack',
      items: [
        {to: '/looks', label: 'Looks'},
        {to: '/SPEC', label: 'Specification'},
        {to: '/PUBLISHING', label: 'Publishing'},
        {href: github, label: 'GitHub', position: 'right'},
      ],
    },
  },
};
