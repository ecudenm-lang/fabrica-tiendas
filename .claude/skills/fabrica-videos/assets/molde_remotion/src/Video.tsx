import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/google-fonts/Montserrat';
import {FPS, linea} from './lib';
import {Subs} from './Subs';

loadFont('normal', {weights: ['700', '800', '900']});

// Molde de calco: cada plano es una toma (public/clips/<id>.mp4) y van SECAS una tras otra, como la referencia.
// Encima solo el karaoke. SUB_Y bajo el mentón: nunca sobre una cara ni sobre la boca de una mascota; en Reels todo lo
// importante entre y 290 y y 1250 (ver tiras.py --zona). Para gráfica: Pro.tsx (Badge, Rotulo, Tachado, Sello…) anclada con w().
const SUB_Y = 1450;
const fr = (s: number) => Math.round(s * FPS);

export const Video: React.FC = () => {
	const f = useCurrentFrame();
	const tl = linea();
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{tl.orden.map((id, i) => {
				const ini = fr(tl.ini[id]);
				const fin = i + 1 < tl.orden.length ? fr(tl.ini[tl.orden[i + 1]]) : fr(tl.total);
				return (
					<Sequence key={id} from={ini} durationInFrames={fin - ini}>
						<OffthreadVideo src={staticFile(`clips/${id}.mp4`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
					</Sequence>
				);
			})}
			<Subs t={f / FPS} tl={tl} y={SUB_Y} ocultar={[]} />
		</AbsoluteFill>
	);
};
