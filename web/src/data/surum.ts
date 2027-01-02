import kaynak from '../../../pars/__init__.py?raw';

const sürüm = /^__version__\s*=\s*["'](\d+\.\d+\.\d+)["']/m.exec(kaynak)?.[1];

if (!sürüm) {
	throw new Error('PARS sürümü pars/__init__.py dosyasında bulunamadı.');
}

export const parSürümü = sürüm;
