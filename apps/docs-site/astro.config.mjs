import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import rehypeMermaid from 'rehype-mermaid';
import { unified } from '@astrojs/markdown-remark';
import starlightLinksValidator from 'starlight-links-validator'

const version = process.env.JIVE_VERSION?.trim();

export default defineConfig({
	site: 'https://impact-initiatives.github.io/',
	base: '/jive',
	trailingSlash: "always",
	vite: {
		define: {
			__DOC_VERSION__: JSON.stringify(process.env.JIVE_VERSION?.trim() || 'unknown'),
		},
	},
	markdown: {
		processor: unified({
			rehypePlugins: [rehypeMermaid],
			gfm: true,
			smartypants: true,
		}),
		syntaxHighlight: {
			type: 'shiki',
			excludeLangs: ['mermaid', 'math'],
		},
	},
	integrations: [
		starlight({
			plugins: [starlightLinksValidator()],
			title: 'Jive Documentation',
			favicon: '/images/JIVE_logo.svg',
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/impact-initiatives/jive' },
			],
			defaultLocale: 'en',
			locales: {
				en: { label: 'English', lang: 'en' },
				fr: { label: 'Français - AI', lang: 'fr' },
			},
			sidebar: [
				{
					label: 'Argus',
					items: [{ autogenerate: { "directory": "Argus", collapsed: true, } }]
				},
				{
					label: 'Hermes',
					items: [{ autogenerate: { "directory": "Hermes", collapsed: true, } }]
				},
				{
					label: 'Resources',
					items: [{ autogenerate: { "directory": "Resources", collapsed: true, } }],
					translations: {
						'fr': 'Ressources',
					},
				},
			],
			components: {
				SiteTitle: './src/components/VersionSiteTitle.astro',
			},
		}),
	],
});