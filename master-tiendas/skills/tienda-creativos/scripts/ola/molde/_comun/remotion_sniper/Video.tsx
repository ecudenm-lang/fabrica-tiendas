import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/google-fonts/Montserrat';
import {FPS, linea, beat} from './lib';
import {Subs} from './Subs';
import {Rotulo} from './Pro';
import T from './tiempos.json';
import C from './cierre.json';   // lo escribe arma_sniper.py desde ola.json «cierre»: titulo[2], sub[], acento, fondo

loadFont('normal', {weights: ['700', '800', '900']});

// Molde SNIPER (nació en la Ola 1 de MyTienda1): gancho + cuerpo + cierre, las tomas SECAS una tras otra como la referencia.
// tiempos.json lo escribe _comun/arma_sniper.py (una variante por gancho). Cada beat puede traer «sup» = texto en pantalla.
// El beat «FIN» no tiene clip: es el cierre con el producto, el logo y los textos de cierre.json.
const SUB_Y = 1450;
const SUP_Y = 330;          // planos sin persona hablando: arriba, dentro de la zona segura
const SUP_Y_HABLA = 1180;   // planos con alguien hablando a cámara: sobre los subtítulos, nunca sobre la cara
const fr = (s: number) => Math.round(s * FPS);
const SUPS = Object.fromEntries((T.beats as {id: string; sup?: string}[]).map((b) => [b.id, b.sup || '']));
// sup_y (plan): 'arriba' | 'abajo' fuerza la posición cuando la cara cae donde iría el rótulo (la niña baja en cuadro, el push-in)
const SUP_POS = Object.fromEntries((T.beats as {id: string; habla?: boolean; sup_y?: string}[]).map((b) => [
	b.id, b.sup_y === 'arriba' ? SUP_Y : b.sup_y === 'abajo' ? SUP_Y_HABLA : b.habla ? SUP_Y_HABLA : SUP_Y]));
// el Rótulo se desvanece palabra por palabra hasta ~0,6 s después de «hasta»: se adelanta para que nada pase al plano siguiente
const fin_sup = (ini: number, dur: number) => Math.max(ini + 0.8, ini + dur - 0.75);

const parte = (s: string, max = 20): string[] => {
	const out: string[] = [];
	let cur = '';
	for (const w of s.split(' ')) {
		if (cur && (cur + ' ' + w).length > max) {
			out.push(cur);
			cur = w;
		} else cur = cur ? cur + ' ' + w : w;
	}
	if (cur) out.push(cur);
	return out;
};

const Cierre: React.FC<{t: number}> = ({t}) => {
	const a = interpolate(t, [0, 0.5], [0, 1], {extrapolateRight: 'clamp'});
	return (
		<AbsoluteFill style={{backgroundColor: C.fondo}}>
			<Img src={staticFile('fin_producto.png')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', opacity: 0.55, transform: `scale(${1.04 + t * 0.01})`}} />
			<AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(13,17,20,0.85) 0%, rgba(13,17,20,0.2) 45%, rgba(13,17,20,0.9) 100%)'}} />
			<Img src={staticFile('logo_blanco.png')} style={{position: 'absolute', top: 300, left: 140, width: 800, opacity: a}} />
			<Rotulo t={t} at={0.25} y={1250} size={88}
				lineas={C.titulo.map((txt: string, k: number) => [k === C.titulo.length - 1 ? {txt, acento: C.acento} : {txt}])} />
			{C.sub.length > 0 && <Rotulo t={t} at={0.55} y={1530} size={44} lineas={C.sub.map((txt: string) => [{txt}])} />}
		</AbsoluteFill>
	);
};

export const Video: React.FC = () => {
	const f = useCurrentFrame();
	const t = f / FPS;
	const tl = linea();
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{tl.orden.map((id, i) => {
				const ini = fr(tl.ini[id]);
				const fin = i + 1 < tl.orden.length ? fr(tl.ini[tl.orden[i + 1]]) : fr(tl.total);
				return (
					<Sequence key={id} from={ini} durationInFrames={fin - ini}>
						{id === 'FIN' ? (
							<Cierre t={t - tl.ini[id]} />
						) : (
							<OffthreadVideo src={staticFile(`clips/${id}.mp4`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
						)}
					</Sequence>
				);
			})}
			{tl.orden.filter((id) => SUPS[id] && id !== 'FIN').map((id) => (
				<Rotulo key={'s' + id} t={t} at={tl.ini[id] + 0.1} hasta={fin_sup(tl.ini[id], beat(id).dur)} y={SUP_POS[id]} size={54}
					lineas={parte(SUPS[id]).map((ln, k) => [k === 0 ? {txt: ln, acento: C.acento} : {txt: ln}])} />
			))}
			<Subs t={t} tl={tl} y={SUB_Y} ocultar={tl.orden.includes('FIN') ? [[tl.ini['FIN'], tl.total + 1]] : []} />
		</AbsoluteFill>
	);
};
