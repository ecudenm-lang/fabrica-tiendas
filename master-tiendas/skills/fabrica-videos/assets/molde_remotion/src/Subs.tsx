import React from 'react';
import {FUENTE} from './Pro';
import {beat, norm, Palabra, TL} from './lib';

// Karaoke sobrio (Estratega 7.2 + pedido del usuario): 3-4 palabras por trozo, Montserrat blanca con borde fino,
// la palabra que se está diciendo en amarillo; sin caja, sin rebote. Cifras en número.
const REEMPLAZOS: [string[], string][] = [
	[['ciento', 'cincuenta'], '150'],
	[['ese', 'alilcisteina'], 'S-alil-cisteína'],
	[['ciento', 'veintitantos'], '120 y tantos'],
	[['veinticuatro'], '24'],
	[['sesenta'], '60'],
	[['cincuenta'], '50'],
	[['diez', 'por', 'ciento'], '10 %'],
];
type Tok = {txt: string; s: number; e: number; fin: boolean};
type Trozo = {toks: Tok[]; s: number; e: number};

const trozosDe = (tl: TL): Trozo[] => {
	const res: Trozo[] = [];
	for (const id of tl.orden) {
		const o = tl.ini[id];
		const ps = beat(id).palabras as Palabra[];
		const toks: Tok[] = [];
		for (let i = 0; i < ps.length; i++) {
			let hecho = false;
			for (const [seq, rep] of REEMPLAZOS) {
				const tr = ps.slice(i, i + seq.length);
				if (tr.length === seq.length && tr.every((p, k) => norm(p[0]) === seq[k])) {
					const punt = tr[tr.length - 1][0].match(/[.,:;?!]+$/)?.[0] ?? '';
					toks.push({txt: rep + punt, s: o + tr[0][1], e: o + tr[tr.length - 1][2], fin: !!punt});
					i += seq.length - 1;
					hecho = true;
					break;
				}
			}
			if (!hecho) toks.push({txt: ps[i][0], s: o + ps[i][1], e: o + ps[i][2], fin: /[.,:;?!…]$/.test(ps[i][0])});
		}
		if (toks.length) toks[toks.length - 1].fin = true;
		let cur: Tok[] = [];
		const cierra = () => {
			if (cur.length) res.push({toks: cur, s: cur[0].s, e: cur[cur.length - 1].e});
			cur = [];
		};
		for (const t of toks) {
			cur.push(t);
			const largo = cur.map((x) => x.txt).join(' ').length;
			if (t.fin || cur.length >= 4 || largo >= 18) cierra();
		}
		cierra();
	}
	for (let i = 0; i < res.length; i++) {
		const sig = res[i + 1];
		res[i].e = sig ? Math.min(sig.s, res[i].e + 0.35) : res[i].e + 0.35;
	}
	return res;
};

const CACHE = new Map<TL, Trozo[]>();
export const Subs: React.FC<{t: number; tl: TL; y: number; ocultar: [number, number][]}> = ({t, tl, y, ocultar}) => {
	if (ocultar.some(([a, b]) => t >= a && t < b)) return null;
	if (!CACHE.has(tl)) CACHE.set(tl, trozosDe(tl));
	const tr = CACHE.get(tl)!.find((x) => t >= x.s - 0.03 && t < x.e);
	if (!tr) return null;
	let act = 0;
	tr.toks.forEach((tok, i) => {
		if (t >= tok.s - 0.03) act = i;
	});
	return (
		<div style={{position: 'absolute', left: 50, right: 50, top: y, display: 'flex', justifyContent: 'center', flexWrap: 'wrap', columnGap: 16, rowGap: 4}}>
			{tr.toks.map((tok, i) => {
				const activa = i === act;
				return (
					<span key={i} style={{fontFamily: FUENTE, fontWeight: 800, fontSize: 60, lineHeight: 1.12, color: activa ? '#FFD60A' : '#fff',
						WebkitTextStroke: '7px #000', paintOrder: 'stroke fill', textShadow: '0 4px 14px rgba(0,0,0,0.55)'}}>
						{tok.txt.replace(/[.,:;…]+$/, '')}
					</span>
				);
			})}
		</div>
	);
};
