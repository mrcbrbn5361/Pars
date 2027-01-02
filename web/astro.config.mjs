// @ts-check
import { readFileSync } from 'node:fs';
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

// PARS sözdizimi vurgulama için VSCode dil bilgisini kullan.
const parsDilbilgisi = JSON.parse(
	readFileSync(
		new URL('../vscode-uzantisi/syntaxes/pars.tmLanguage.json', import.meta.url),
		'utf8'
	)
);
parsDilbilgisi.name = 'pars';

// https://astro.build/config
export default defineConfig({
	site: 'https://mrcbrbn5361.github.io',
	base: '/Pars',
	redirects: {
		'/ogreticiler': '/Pars/hizli-baslangic',
		'/ogreticiler/genel-bakis': '/Pars/baslangic/genel-bakis',
		'/ogreticiler/ilk-program': '/Pars/baslangic/ilk-program',
		'/baslangic/kurulum': '/Pars/nasil-yapilir/kurulum',
		'/baslangic/repl': '/Pars/nasil-yapilir/repl',
		'/baslangic/komut-satiri': '/Pars/komutlar',
		'/referans': '/Pars/basvuru',
		'/referans/anahtar-kelimeler': '/Pars/basvuru/anahtar-kelimeler',
		'/referans/operatorler': '/Pars/basvuru/operatorler',
		'/referans/yerlesik-fonksiyonlar': '/Pars/basvuru/yerlesik-fonksiyonlar',
		'/referans/standart-kutuphane': '/Pars/basvuru/standart-kutuphane',
		'/topluluk': '/Pars/aciklamalar/topluluk',
		'/hakkinda': '/Pars/aciklamalar/hakkinda',
		'/hakinda': '/Pars/aciklamalar/hakkinda',
		'/kurulum': '/Pars/nasil-yapilir/kurulum',
		'/baslangic': '/Pars/hizli-baslangic',
		'/nasil-yapilir/komut-satiri': '/Pars/komutlar',
	},
	integrations: [
		starlight({
			title: 'PARS',
			description: 'PARS — Türkçe Programlama Dili. Pars gibi hızlı, Türkçe gibi güzel.',
			defaultLocale: 'root',
			locales: {
				root: { label: 'Türkçe', lang: 'tr' },
			},
			logo: {
				src: './src/assets/pars.svg',
				alt: 'PARS',
			},
			customCss: ['./src/styles/tema.css'],
			components: {
				Header: './src/components/SiteHeader.astro',
				PageFrame: './src/components/SiteFrame.astro',
				TableOfContents: './src/components/TableOfContents.astro',
				MobileTableOfContents: './src/components/MobileTableOfContents.astro',
			},
			expressiveCode: {
				shiki: { langs: [parsDilbilgisi] },
			},
			head: [
				{
					tag: 'link',
					attrs: { rel: 'icon', type: 'image/svg+xml', href: '/Pars/favicon.svg' },
				},
			],
			social: [
				{
					icon: 'github',
					label: 'GitHub',
					href: 'https://github.com/mrcbrbn5361/Pars',
				},
			],
			sidebar: [
				{ label: 'Hızlı Başlangıç', slug: 'hizli-baslangic' },
				{
					label: 'Giriş',
					items: [
						{ label: 'Belgeler', slug: 'belgeler' },
						{ label: 'Özellikler', slug: 'ozellikler' },
						{ label: 'Benchmark', slug: 'benchmark' },
						{ label: 'Komutlar', slug: 'komutlar' },
						{ label: 'Katkı Sağla', slug: 'katki-sagla' },
					],
				},
				{
					label: 'Eğitimler',
					items: [
						{ label: 'Dile Genel Bakış', slug: 'baslangic/genel-bakis' },
						{ label: 'İlk Program', slug: 'baslangic/ilk-program' },
					],
				},
				{
					label: 'Nasıl Yapılır',
					items: [
						{ label: 'Kurulum', slug: 'nasil-yapilir/kurulum' },
						{ label: 'Etkileşimli Mod (REPL)', slug: 'nasil-yapilir/repl' },
					],
				},
				{
					label: 'Başvuru',
					items: [
						{ label: 'Dil Referansı', slug: 'basvuru' },
						{ label: 'Anahtar Kelimeler', slug: 'basvuru/anahtar-kelimeler' },
						{ label: 'Operatörler ve Değerler', slug: 'basvuru/operatorler' },
						{ label: 'Yerleşik Fonksiyonlar', slug: 'basvuru/yerlesik-fonksiyonlar' },
						{ label: 'Standart Kütüphane', slug: 'basvuru/standart-kutuphane' },
						{ label: 'Paketler', slug: 'paketler' },
						{ label: 'pars-turkce-dil', slug: 'paketler/pars-turkce-dil' },
					],
				},
				{
					label: 'Açıklamalar',
					items: [
						{ label: 'Topluluk', slug: 'aciklamalar/topluluk' },
						{ label: 'Hakkında', slug: 'aciklamalar/hakkinda' },
					],
				},
			],
		}),
	],
});
