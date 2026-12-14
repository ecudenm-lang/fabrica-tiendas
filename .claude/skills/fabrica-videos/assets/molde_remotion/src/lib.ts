import T from './tiempos.json';

export const FPS = 30;
export type Palabra = [string, number, number];

// tiempos.json lo escribe scripts/tiempos.py: {beats: [{id, ini, dur, palabras: [[texto, ini, fin], …]}]}
// Las tomas van en el orden de tiempos.json (= el de jobs.json = el de plan.ESCENAS).
type Beat = {id: string; dur: number; palabras: Palabra[]};
const LISTA = T.beats as Beat[];
const BEATS: Record<string, Beat> = Object.fromEntries(LISTA.map((b) => [b.id, b]));
export const ORDEN = LISTA.map((b) => b.id);

export type TL = {orden: string[]; ini: Record<string, number>; total: number};
export const linea = (): TL => {
	const ini: Record<string, number> = {};
	let t = 0;
	for (const id of ORDEN) {
		ini[id] = t;
		t += BEATS[id].dur;
	}
	return {orden: ORDEN, ini, total: t};
};

export const norm = (s: string) =>
	s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]/g, '');

export const beat = (id: string) => {
	const b = BEATS[id];
	if (!b) throw new Error('beat ' + id);
	return b;
};

// w('P05', 'placa') = segundo GLOBAL en que empieza la palabra «placa» del beat P05 (occ = n-ésima aparición).
// Todo lo gráfico se ancla así: entra en la PALABRA que lo nombra.
export const w = (id: string, palabra: string, occ = 1, borde: 's' | 'e' = 's') => {
	const tl = linea();
	let n = 0;
	for (const p of beat(id).palabras) {
		if (norm(p[0]) === norm(palabra) && ++n === occ) return tl.ini[id] + (borde === 's' ? p[1] : p[2]);
	}
	throw new Error(`palabra «${palabra}» no está en ${id}`);
};
