import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

// This runs in Node.js - Don't use client-side code here (browser APIs, JSX...)

const config: Config = {
  title: 'DataEngLab Docs',
  tagline: 'Make Data Simple',
  favicon: 'img/favicon.ico',

  // Future flags, see https://docusaurus.io/docs/api/docusaurus-config#future
  future: {
    v4: true, // Improve compatibility with the upcoming Docusaurus v4
  },

  // Set the production url of your site here
  url: 'https://docs.dataenglab.com',
  // Set the /<baseUrl>/ pathname under which your site is served
  // For GitHub pages deployment, it is often '/<projectName>/'
  baseUrl: '/',

  // GitHub pages deployment config.
  // If you aren't using GitHub pages, you don't need these.
  organizationName: 'dataeng-lab', // Usually your GitHub org/user name.
  projectName: 'docs', // Usually your repo name.

  onBrokenLinks: 'warn', // throw
  onBrokenMarkdownLinks: 'warn', // warn

  // Even if you don't use internationalization, you can use this field to set
  // useful metadata like html lang. For example, if your site is Chinese, you
  // may want to replace "en" with "zh-Hans".
  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: './sidebars.ts',
          // Please change this to your repo.
          // Remove this to remove the "edit this page" links.
          editUrl:
            'https://github.com/facebook/docusaurus/tree/main/packages/create-docusaurus/templates/shared/',
        },
        blog: {
          showReadingTime: true,
          feedOptions: {
            type: ['rss', 'atom'],
            xslt: true,
          },
          // Please change this to your repo.
          // Remove this to remove the "edit this page" links.
          editUrl:
            'https://github.com/facebook/docusaurus/tree/main/packages/create-docusaurus/templates/shared/',
          // Useful options to enforce blogging best practices
          onInlineTags: 'warn',
          onInlineAuthors: 'warn',
          onUntruncatedBlogPosts: 'warn',
        },
        theme: {
          customCss: './src/css/custom.css',
        },
      } satisfies Preset.Options,
    ],
  ],

  themeConfig: {
    // Replace with your project's social card
    image: 'img/docusaurus-social-card.jpg',
    announcementBar: {
      id: 'practice_on_dataenglab',
      content:
        'Ready to put this into practice? Try the hands-on exercises on <a target="_blank" rel="noopener noreferrer" href="https://dataenglab.com/">dataenglab.com</a> →',
      isCloseable: true,
    },
    navbar: {
      title: 'Docs',
      logo: {
        alt: 'DataEngLab',
        src: 'img/dataenglab-logo.png',
        srcDark: 'img/dataenglab-logo-dark.png',
      },
      items: [
        {
          type: 'docSidebar',
          sidebarId: 'bigdataSidebar',
          position: 'left',
          label: 'Data',
        },
        {
          type: 'docSidebar',
          sidebarId: 'programmingSidebar',
          position: 'left',
          label: 'Programming',
        },
        {
          type: 'docSidebar',
          sidebarId: 'cloudSidebar',
          position: 'left',
          label: 'Cloud',
        },
        {
          type: 'docSidebar',
          sidebarId: 'devopsSidebar',
          position: 'left',
          label: 'DevOps',
        },
        {
          type: 'docSidebar',
          sidebarId: 'securitySidebar',
          position: 'left',
          label: 'Security',
        },
        {
          type: 'docSidebar',
          sidebarId: 'aiSidebar',
          position: 'left',
          label: 'Agentic AI',
        },
        {
          type: 'docsVersionDropdown',
          position: 'right',
        },
        {
          href: 'https://github.com/dataeng-lab/docs',
          label: 'GitHub',
          position: 'right',
        },
      ],
    },
    footer: {
      style: 'dark',
      links: [
        {
          title: 'Community',
          items: [
            {
              label: 'Stack Overflow',
              href: 'https://stackoverflow.com/questions/tagged/docusaurus',
            },
            {
              label: 'Discord',
              href: 'https://discordapp.com/invite/docusaurus',
            },
            {
              label: 'X',
              href: 'https://x.com/docusaurus',
            },
          ],
        },
        {
          title: 'More',
          items: [
            {
              label: 'Blog',
              to: 'https://dataenglab.com/community/blog/',
            },
            {
              label: 'GitHub',
              href: 'https://github.com/dataeng-lab/docs.git',
            },
          ],
        },
      ],
      copyright: `Copyright © ${new Date().getFullYear()} DataEngLab.`,
    },
    algolia: {
    appId: 'YOUR_APP_ID',
    apiKey: 'YOUR_SEARCH_API_KEY', // search-only, never admin
    indexName: 'YOUR_INDEX_NAME',

    // Good defaults
    contextualSearch: true, // auto-filter by current context (lang/version)
    searchParameters: {},   // add facets here if you use i18n/versions later

    // You’re deploying to / on GitHub Pages:
    // If search results ever drop you at wrong paths,
    // uncomment the following line to normalize result URLs.
    // replaceSearchResultPathname: '/',
  },
    prism: {
      theme: prismThemes.github,
      darkTheme: prismThemes.dracula,
    },
  } satisfies Preset.ThemeConfig,
};

export default config;
