import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import rehypeMermaid from 'rehype-mermaid';
import { unified } from '@astrojs/markdown-remark';

export default defineConfig({
	site: 'https://impact-initiatives.github.io/',
	base: '/jive',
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
			title: 'Jive Documentation',
			favicon: '/public/images/JIVE_logo.svg',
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
					items: [{ autogenerate: { "directory": "argus", collapsed: true, } }]
				},
				{
					label: 'Hermes',
					items: [{ autogenerate: { "directory": "hermes", collapsed: true, } }]
				},
			],
		}),
	],
});