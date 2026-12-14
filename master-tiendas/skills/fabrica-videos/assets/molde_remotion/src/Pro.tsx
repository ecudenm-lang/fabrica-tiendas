import React from 'react';
import {interpolate, spring, Easing} from 'remotion';
import {FPS} from './lib';

export const FUENTE = 'Montserrat, sans-serif';
export const EXPO = Easing.bezier(0.16, 1, 0.3, 1);
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const pr = (t: number, a: number, d: number, easing = EXPO) => interpolate(t, [a, a + d], [0, 1], {...CL, easing});
const sp = (t: number, a: number, damping = 12, stiffness = 180) =>
	t < a ? 0 : spring({frame: (t - a) * FPS, fps: FPS, config: {damping, stiffness, mass: 0.6}});

// ------------------------------------------------------------------ íconos (trazo 24x24)
export type Icono = 'check' | 'x' | 'hoja' | 'gota' | 'reloj' | 'camion' | 'escudo' | 'burbujas' | 'ola' | 'luna' | 'sol' | 'mira' | 'remedio' | 'b1';
const ICONOS: Record<Icono, React.ReactNode> = {
	check: <path d="M5 12.5l4.3 4.3L19 7.2" />,
	x: <path d="M6.5 6.5l11 11M17.5 6.5l-11 11" />,
	hoja: <><path d="M5.5 19C5.5 10.5 11 5 19.5 4.5 19.5 13.5 14 19 5.5 19z" /><path d="M5.5 19l8-8" /></>,
	gota: <path d="M12 3.2s6.2 7 6.2 11.1a6.2 6.2 0 0 1-12.4 0C5.8 10.2 12 3.2 12 3.2z" />,
	reloj: <><circle cx="12" cy="12" r="8.6" /><path d="M12 7.2V12l3.2 2.1" /></>,
	camion: <><path d="M2.8 6.5h11v9.3h-11z" /><path d="M13.8 9.6h4l3.4 3.4v2.8h-7.4" /><circle cx="7" cy="17.4" r="1.8" /><circle cx="17.3" cy="17.4" r="1.8" /></>,
	escudo: <><path d="M12 3l7.3 3v5.8c0 4.6-3.1 7.7-7.3 9.2-4.2-1.5-7.3-4.6-7.3-9.2V6z" /><path d="M8.6 12.2l2.4 2.4 4.6-4.8" /></>,
	burbujas: <><circle cx="9" cy="14" r="4.6" /><circle cx="16.5" cy="8" r="3" /><circle cx="17" cy="16.5" r="1.8" /></>,
	ola: <><path d="M3 9c2.2-2 4.3-2 6.5 0s4.3 2 6.5 0 4.3-2 5-1" /><path d="M3 15c2.2-2 4.3-2 6.5 0s4.3 2 6.5 0 4.3-2 5-1" /></>,
	luna: <path d="M19.5 14.6A8 8 0 1 1 9.4 4.5a6.4 6.4 0 0 0 10.1 10.1z" />,
	sol: <><circle cx="12" cy="12" r="4" /><path d="M12 2.8v2.4M12 18.8v2.4M2.8 12h2.4M18.8 12h2.4M5.5 5.5l1.7 1.7M16.8 16.8l1.7 1.7M5.5 18.5l1.7-1.7M16.8 7.2l1.7-1.7" /></>,
	mira: <><circle cx="12" cy="12" r="8.5" /><circle cx="12" cy="12" r="3.5" /><path d="M12 1.5v4M12 18.5v4M1.5 12h4M18.5 12h4" /></>,
	remedio: <><rect x="3.5" y="8.5" width="17" height="7" rx="3.5" transform="rotate(-35 12 12)" /><path d="M9.8 8.9l4.4 6.2" /></>,
	b1: <text x="12" y="16.3" textAnchor="middle" fontSize="11.5" fontWeight="900" fill="#fff" stroke="none" fontFamily={FUENTE}>B1</text>,
};
export const Ico: React.FC<{i: Icono; size: number; color?: string; grosor?: number}> = ({i, size, color = '#fff', grosor = 2.6}) => (
	<svg viewBox="0 0 24 24" width={size} height={size} fill="none" stroke={color} strokeWidth={grosor} strokeLinecap="round" strokeLinejoin="round">{ICONOS[i]}</svg>
);

const aclara = (hex: string, k: number) => {
	const n = parseInt(hex.slice(1), 16);
	const c = (v: number) => Math.min(255, Math.round(v + (255 - v) * k));
	return `rgb(${c(n >> 16)},${c((n >> 8) & 255)},${c(n & 255)})`;
};

export const vidrio = (tema: 'oscuro' | 'claro'): React.CSSProperties => tema === 'oscuro' ? {
	background: 'linear-gradient(135deg, rgba(28,34,40,0.82) 0%, rgba(10,14,18,0.72) 100%)',
	border: '1.5px solid rgba(255,255,255,0.16)',
	boxShadow: '0 22px 50px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.22)',
	backdropFilter: 'blur(18px) saturate(140%)', color: '#fff',
} : {
	background: 'linear-gradient(135deg, rgba(255,255,255,0.96) 0%, rgba(240,245,247,0.9) 100%)',
	border: '1.5px solid rgba(255,255,255,0.9)',
	boxShadow: '0 22px 50px rgba(0,0,0,0.35), inset 0 -2px 0 rgba(0,0,0,0.06)',
	backdropFilter: 'blur(18px)', color: '#0f1b22',
};

// ------------------------------------------------------------------ BADGE
type BadgeP = {
	t: number; at: number; hasta?: number; x: number; y: number; align?: 'left' | 'right' | 'center'; vcentro?: boolean;
	texto: string; kicker?: string; icono?: Icono; num?: string; acento?: string; size?: number; tema?: 'oscuro' | 'claro';
};
export const Badge: React.FC<BadgeP> = ({t, at, hasta, x, y, align = 'left', vcentro, texto, kicker, icono, num, acento = '#199B62', size = 44, tema = 'oscuro'}) => {
	if (t < at) return null;
	const pin = pr(t, at, 0.65);
	const pout = hasta !== undefined ? pr(t, hasta, 0.35, Easing.in(Easing.cubic)) : 0;
	if (pout >= 1) return null;
	const r = pin * (1 - pout);
	const R = size * 0.42;
	const clip = align === 'left' ? `inset(-60px ${(1 - r) * 100}% -60px -60px round ${R}px)`
		: align === 'right' ? `inset(-60px -60px -60px ${(1 - r) * 100}% round ${R}px)`
		: `inset(-60px ${(1 - r) * 50}% -60px ${(1 - r) * 50}% round ${R}px)`;
	const tx = align === 'right' ? '-100%' : align === 'center' ? '-50%' : '0';
	const ty = vcentro ? '-50%' : '0';
	const sIco = sp(t, at + 0.12, 11, 220);
	const pTxt = pr(t, at + 0.16, 0.55);
	const pK = pr(t, at + 0.1, 0.55);
	const brillo = pr(t, at + 0.38, 0.9, Easing.inOut(Easing.quad));
	const tile = size * 1.3;
	const colTxt = tema === 'oscuro' ? '#fff' : '#0f1b22';
	return (
		<div style={{position: 'absolute', left: x, top: y, transform: `translate(${tx}, ${ty}) translateY(${(1 - pin) * 18 - pout * 10}px)`, clipPath: clip, opacity: Math.min(1, pin * 3) * (1 - pout)}}>
			<div style={{...vidrio(tema), position: 'relative', overflow: 'hidden', display: 'flex', alignItems: 'center', gap: size * 0.38,
				padding: `${size * 0.26}px ${size * 0.6}px ${size * 0.26}px ${size * 0.26}px`, borderRadius: R}}>
				{icono || num ? (
					<div style={{width: tile, height: tile, borderRadius: size * 0.3, flex: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center',
						background: `linear-gradient(145deg, ${aclara(acento, 0.18)} 0%, ${acento} 100%)`, boxShadow: `0 6px 18px ${acento}66, inset 0 1px 0 rgba(255,255,255,0.35)`,
						transform: `scale(${sIco}) rotate(${(1 - sIco) * -40}deg)`}}>
						{num ? <span style={{fontFamily: FUENTE, fontWeight: 900, fontSize: size * 0.72, color: '#fff'}}>{num}</span> : <Ico i={icono!} size={size * 0.78} />}
					</div>
				) : null}
				<div style={{display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
					{kicker ? (
						<div style={{overflow: 'hidden'}}>
							<div style={{fontFamily: FUENTE, fontWeight: 700, fontSize: size * 0.4, letterSpacing: size * 0.09, color: tema === 'oscuro' ? aclara(acento, 0.35) : acento,
								textTransform: 'uppercase', lineHeight: 1.25, transform: `translateY(${(1 - pK) * 110}%)`, whiteSpace: 'nowrap'}}>{kicker}</div>
						</div>
					) : null}
					<div style={{overflow: 'hidden', paddingBottom: 2}}>
						<div style={{fontFamily: FUENTE, fontWeight: 900, fontSize: size, letterSpacing: size * 0.02, color: colTxt, lineHeight: 1.08,
							transform: `translateY(${(1 - pTxt) * 110}%)`, whiteSpace: 'nowrap'}}>{texto}</div>
					</div>
				</div>
				<div style={{position: 'absolute', inset: 0, pointerEvents: 'none', transform: `translateX(${-130 + brillo * 260}%) skewX(-18deg)`,
					background: 'linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.28) 50%, rgba(255,255,255,0) 100%)', width: '45%'}} />
			</div>
		</div>
	);
};

// ------------------------------------------------------------------ CALLOUT del mapa (punto que late + línea en codo + badge)
export const Callout: React.FC<{t: number; at: number; hasta?: number; cx: number; cy: number; lado: 'izq' | 'der'; largo?: number; dy?: number;
	texto: string; kicker?: string; icono?: Icono; num?: string; acento: string; size?: number}> = ({t, at, hasta, cx, cy, lado, largo = 170, dy = 0, texto, kicker, icono, num, acento, size = 36}) => {
	if (t < at) return null;
	const s = lado === 'der' ? 1 : -1;
	const ex = cx + s * 60;
	const ey = cy + dy;
	const fx = cx + s * largo;
	const L = Math.hypot(ex - cx, ey - cy) + Math.abs(fx - ex);
	const pl = pr(t, at, 0.45);
	const pout = hasta !== undefined ? pr(t, hasta, 0.3) : 0;
	const nucleo = sp(t, at, 10, 260);
	const fase = ((t - at) % 1.3) / 1.3;
	return (
		<>
			<svg style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, overflow: 'visible', opacity: 1 - pout}} viewBox="0 0 1080 1920">
				{[0, 0.5].map((o) => {
					const f = (fase + o) % 1;
					return <circle key={o} cx={cx} cy={cy} r={10 + f * 46} fill="none" stroke={acento} strokeWidth={3} opacity={(1 - f) * 0.7 * Math.min(1, (t - at) * 4)} />;
				})}
				<path d={`M ${cx} ${cy} L ${ex} ${ey} L ${fx} ${ey}`} fill="none" stroke="#fff" strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" opacity={0.85}
					strokeDasharray={L} strokeDashoffset={L * (1 - pl)} />
				<path d={`M ${cx} ${cy} L ${ex} ${ey} L ${fx} ${ey}`} fill="none" stroke={acento} strokeWidth={3.5} strokeLinecap="round" strokeLinejoin="round"
					strokeDasharray={L} strokeDashoffset={L * (1 - pl)} />
				<circle cx={cx} cy={cy} r={11 * nucleo} fill={acento} stroke="#fff" strokeWidth={4} />
			</svg>
			<Badge t={t} at={at + 0.3} hasta={hasta} x={fx + s * 6} y={ey} vcentro align={lado === 'der' ? 'left' : 'right'} texto={texto} kicker={kicker} icono={icono} num={num} acento={acento} size={size} />
		</>
	);
};

// ------------------------------------------------------------------ ROTULO: titular palabra por palabra con palabra-acento en caja
export type Palabra = {txt: string; acento?: string; colorTxt?: string};
export const Rotulo: React.FC<{t: number; at: number; hasta?: number; y: number; lineas: Palabra[][]; size?: number; estatico?: boolean}> = ({t, at, hasta, y, lineas, size = 72, estatico}) => {
	if (t < at && !estatico) return null;
	let k = 0;
	return (
		<div style={{position: 'absolute', left: 30, right: 30, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: size * 0.14}}>
			{lineas.map((ln, i) => (
				<div key={i} style={{display: 'flex', gap: size * 0.24, alignItems: 'center'}}>
					{ln.map((p, j) => {
						const d = 0.05 * k++;
						const pin = estatico ? 1 : pr(t, at + d, 0.6);
						const pout = hasta !== undefined ? pr(t, hasta + d * 0.6, 0.4, Easing.in(Easing.cubic)) : 0;
						const caja = p.acento ? pr(t, at + d - 0.04, 0.45) : 0;
						const cajaVis = estatico ? 1 : caja;
						return (
							<div key={j} style={{position: 'relative', overflow: 'hidden', padding: p.acento ? `${size * 0.04}px ${size * 0.2}px` : `${size * 0.04}px 0`}}>
								{p.acento ? (
									<div style={{position: 'absolute', inset: 0, background: p.acento, borderRadius: size * 0.14, transformOrigin: 'left center',
										transform: `scaleX(${cajaVis * (1 - pout)})`, boxShadow: `0 10px 30px ${p.acento}55`}} />
								) : null}
								<div style={{position: 'relative', fontFamily: FUENTE, fontWeight: 900, fontSize: size, lineHeight: 1.05, textTransform: 'uppercase', letterSpacing: size * 0.01,
									color: p.colorTxt ?? (p.acento ? '#111' : '#fff'), textShadow: p.acento ? 'none' : '0 6px 26px rgba(0,0,0,0.7), 0 2px 4px rgba(0,0,0,0.6)',
									transform: `translateY(${(1 - pin) * 110 - pout * 110}%)`}}>{p.txt}</div>
							</div>
						);
					})}
				</div>
			))}
		</div>
	);
};

// ------------------------------------------------------------------ TACHADO: "NO ES / GRASA" con barra roja que cruza
export const Tachado: React.FC<{t: number; at: number; tachaEn: number; y: number; arriba: string; palabra: string; color?: string}> = ({t, at, tachaEn, y, arriba, palabra, color = '#FF3B30'}) => {
	if (t < at) return null;
	const pa = pr(t, at, 0.55);
	const pb = pr(t, at + 0.08, 0.6);
	const pt = pr(t, tachaEn, 0.32, Easing.out(Easing.cubic));
	const golpe = t > tachaEn + 0.32 ? Math.max(0, 1 - (t - tachaEn - 0.32) / 0.25) : 0;
	const sh = golpe * 8 * Math.sin((t - tachaEn) * 90);
	return (
		<div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `translateX(${sh}px)`}}>
			<div style={{position: 'absolute', left: '50%', top: '50%', width: 900, height: 420, transform: `translate(-50%,-50%) scale(${0.6 + 0.4 * pa})`, opacity: pa,
				background: 'rgba(5,10,14,0.88)', borderRadius: '50%', filter: 'blur(45px)'}} />
			<div style={{overflow: 'hidden', position: 'relative'}}>
				<div style={{fontFamily: FUENTE, fontWeight: 800, fontSize: 60, letterSpacing: 14, color: '#fff', textShadow: '0 6px 24px rgba(0,0,0,0.7)', transform: `translateY(${(1 - pa) * 110}%)`}}>{arriba}</div>
			</div>
			<div style={{position: 'relative', overflow: 'visible'}}>
				<div style={{overflow: 'hidden'}}>
					<div style={{fontFamily: FUENTE, fontWeight: 900, fontSize: 176, lineHeight: 1, letterSpacing: 2, color: '#fff', opacity: 1,
						textShadow: '0 0 24px rgba(0,0,0,0.85), 0 10px 40px rgba(0,0,0,0.8)', transform: `translateY(${(1 - pb) * 110}%)`}}>{palabra}</div>
				</div>
				<div style={{position: 'absolute', left: -24, right: -24, top: '50%', height: 30, marginTop: -8, background: color, borderRadius: 6,
					transformOrigin: 'left center', transform: `rotate(-5deg) scaleX(${pt})`, boxShadow: `0 8px 26px ${color}88`}} />
			</div>
		</div>
	);
};

// ------------------------------------------------------------------ SELLO de goma con textura de tinta y golpe
export const Sello: React.FC<{t: number; at: number; hasta?: number; x: number; y: number; texto: string; color?: string; rot?: number; size?: number; id: string}> = ({
	t, at, hasta, x, y, texto, color = '#E8322B', rot = -8, size = 70, id,
}) => {
	if (t < at) return null;
	const caida = pr(t, at, 0.16, Easing.in(Easing.quad));
	const esc = 1.9 - 0.9 * caida;
	const imp = t - at - 0.16;
	const sh = imp > 0 && imp < 0.25 ? (1 - imp / 0.25) * 9 * Math.sin(imp * 95) : 0;
	const anillo = imp > 0 ? pr(t, at + 0.16, 0.45) : 0;
	const pout = hasta !== undefined ? pr(t, hasta, 0.3) : 0;
	const w = texto.length * size * 0.74 + size * 1.2;
	const h = size * 1.75;
	return (
		<div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) translate(${sh}px, ${sh * 0.4}px) rotate(${rot}deg) scale(${esc})`, opacity: Math.min(1, caida * 3) * (1 - pout)}}>
			<svg width={w + 40} height={h + 40} viewBox={`-20 -20 ${w + 40} ${h + 40}`} style={{overflow: 'visible', filter: 'drop-shadow(0 10px 18px rgba(0,0,0,0.35))'}}>
				<defs>
					<filter id={'tinta_' + id} x="-10%" y="-10%" width="120%" height="120%">
						<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={7} result="n" />
						<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.5 1.5" result="m" />
						<feComposite in="SourceGraphic" in2="m" operator="in" result="c" />
						<feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves={1} seed={3} result="d" />
						<feDisplacementMap in="c" in2="d" scale={4} />
					</filter>
				</defs>
				<rect x={-6 - anillo * 30} y={-6 - anillo * 30} width={w + 12 + anillo * 60} height={h + 12 + anillo * 60} rx={18} fill="none" stroke={color} strokeWidth={4} opacity={(1 - anillo) * 0.6} />
				<g filter={`url(#tinta_${id})`}>
					<rect x={0} y={0} width={w} height={h} rx={14} fill="#fff" />
					<rect x={7} y={7} width={w - 14} height={h - 14} rx={10} fill="none" stroke={color} strokeWidth={size * 0.11} />
					<text x={w / 2} y={h / 2 + size * 0.36} textAnchor="middle" fontFamily={FUENTE} fontWeight={900} fontSize={size} fill={color} letterSpacing={size * 0.04}>{texto}</text>
				</g>
			</svg>
		</div>
	);
};

// ------------------------------------------------------------------ STEPPER (1 → 2 → 3) con línea que se llena
export const Stepper: React.FC<{t: number; x: number; y: number; gap: number; size?: number; items: {at: number; kicker: string; texto: string}[]; acento: string}> = ({t, x, y, gap, size = 40, items, acento}) => {
	const cx = x + size * 0.26 + size * 0.65;
	const cy0 = y + size * 0.26 + size * 0.8;
	return (
		<>
			<svg style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, overflow: 'visible'}} viewBox="0 0 1080 1920">
				{items.slice(1).map((it, i) => {
					const a = cy0 + gap * i;
					const b = cy0 + gap * (i + 1);
					const p = t < items[i].at ? 0 : pr(t, it.at - 0.35, 0.35);
					return (
						<g key={i}>
							<line x1={cx} y1={a} x2={cx} y2={b} stroke="rgba(255,255,255,0.35)" strokeWidth={6} strokeDasharray="2 12" strokeLinecap="round" opacity={t > items[i].at ? 1 : 0} />
							<line x1={cx} y1={a} x2={cx} y2={a + (b - a) * p} stroke={acento} strokeWidth={8} strokeLinecap="round" />
						</g>
					);
				})}
			</svg>
			{items.map((it, i) => (
				<Badge key={i} t={t} at={it.at} x={x} y={y + gap * i} texto={it.texto} kicker={it.kicker} icono="check" acento={acento} size={size} />
			))}
		</>
	);
};

// ------------------------------------------------------------------ RELOJ con anillo de progreso del día
export const Reloj: React.FC<{t: number; a: number; b: number; x: number; y: number; hasta?: number}> = ({t, a, b, x, y, hasta}) => {
	if (t < a) return null;
	const p = pr(t, a, b - a, Easing.inOut(Easing.cubic));
	const min = Math.round(8 * 60 + p * 13 * 60);
	const hh = String(Math.floor(min / 60)).padStart(2, '0');
	const mm = String(min % 60).padStart(2, '0');
	const pin = pr(t, a, 0.6);
	const pout = hasta !== undefined ? pr(t, hasta, 0.3) : 0;
	const R = 34;
	const C = 2 * Math.PI * R;
	const noche = p > 0.6;
	return (
		<div style={{position: 'absolute', left: x, top: y, transform: `translateX(-100%) scale(${0.85 + 0.15 * pin})`, transformOrigin: 'right top', opacity: pin * (1 - pout)}}>
			<div style={{...vidrio('oscuro'), display: 'flex', alignItems: 'center', gap: 20, padding: '16px 30px 16px 18px', borderRadius: 26}}>
				<div style={{position: 'relative', width: 84, height: 84}}>
					<svg width={84} height={84} viewBox="0 0 84 84">
						<circle cx={42} cy={42} r={R} fill="none" stroke="rgba(255,255,255,0.15)" strokeWidth={7} />
						<circle cx={42} cy={42} r={R} fill="none" stroke={noche ? '#8B5CF6' : '#FFC93C'} strokeWidth={7} strokeLinecap="round"
							strokeDasharray={C} strokeDashoffset={C * (1 - Math.max(0.02, p))} transform="rotate(-90 42 42)" />
					</svg>
					<div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
						<Ico i={noche ? 'luna' : 'sol'} size={36} color={noche ? '#C4B5FD' : '#FFC93C'} />
					</div>
				</div>
				<div>
					<div style={{fontFamily: FUENTE, fontWeight: 700, fontSize: 20, letterSpacing: 4, color: 'rgba(255,255,255,0.65)'}}>{noche ? 'NOCHE' : 'MAÑANA'}</div>
					<div style={{fontFamily: FUENTE, fontWeight: 900, fontSize: 60, color: '#fff', lineHeight: 1, fontVariantNumeric: 'tabular-nums'}}>{hh}:{mm}</div>
				</div>
			</div>
		</div>
	);
};

// ------------------------------------------------------------------ PRECIO: "HASTA" + 60% que cuenta + OFF
export const Precio: React.FC<{t: number; at: number; y: number; valor: number}> = ({t, at, y, valor}) => {
	if (t < at) return null;
	const pk = pr(t, at, 0.5);
	const pc = pr(t, at + 0.05, 0.75, Easing.out(Easing.cubic));
	const pb = pr(t, at, 0.5);
	const s = sp(t, at, 9, 200);
	const n = Math.round(valor * pc);
	return (
		<div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
			<div style={{overflow: 'hidden'}}>
				<div style={{fontFamily: FUENTE, fontWeight: 800, fontSize: 44, letterSpacing: 16, color: '#fff', transform: `translateY(${(1 - pk) * 110}%)`, paddingLeft: 16}}>HASTA</div>
			</div>
			<div style={{position: 'relative', display: 'flex', alignItems: 'center', gap: 18, transform: `scale(${0.7 + 0.3 * s}) rotate(-3deg)`}}>
				<div style={{position: 'absolute', inset: '-6px -34px', background: 'linear-gradient(135deg,#FFE45C 0%,#FFC400 100%)', borderRadius: 26, transformOrigin: 'left center',
					transform: `scaleX(${pb})`, boxShadow: '0 20px 60px rgba(255,196,0,0.45), inset 0 2px 0 rgba(255,255,255,0.6)'}} />
				<div style={{position: 'relative', fontFamily: FUENTE, fontWeight: 900, fontSize: 210, lineHeight: 1, color: '#111', fontVariantNumeric: 'tabular-nums', letterSpacing: -4}}>{n}%</div>
				<div style={{position: 'relative', fontFamily: FUENTE, fontWeight: 900, fontSize: 100, lineHeight: 1, color: '#111'}}>OFF</div>
			</div>
		</div>
	);
};

// ------------------------------------------------------------------ BOTÓN CTA con brillo y flecha que rebota
export const Boton: React.FC<{t: number; at: number; y: number; texto: string; color: string}> = ({t, at, y, texto, color}) => {
	if (t < at) return null;
	const s = sp(t, at, 11, 200);
	const ciclo = ((t - at) % 1.6) / 1.6;
	const late = 1 + 0.035 * Math.sin((t - at) * Math.PI * 2 / 0.8);
	const flecha = Math.abs(Math.sin((t - at) * Math.PI * 2 / 0.9)) * 10;
	return (
		<div style={{position: 'absolute', left: 540, top: y, transform: `translateX(-50%) scale(${s * late})`}}>
			<div style={{position: 'relative', overflow: 'hidden', display: 'flex', alignItems: 'center', gap: 22, padding: '30px 70px', borderRadius: 70,
				background: `linear-gradient(180deg, ${aclara(color, 0.2)} 0%, ${color} 100%)`, boxShadow: `0 20px 50px ${color}80, inset 0 2px 0 rgba(255,255,255,0.35), inset 0 -5px 0 rgba(0,0,0,0.18)`,
				border: '3px solid rgba(255,255,255,0.75)'}}>
				<span style={{fontFamily: FUENTE, fontWeight: 900, fontSize: 62, color: '#fff', letterSpacing: 1, whiteSpace: 'nowrap'}}>{texto}</span>
				<svg width={50} height={50} viewBox="0 0 24 24" style={{transform: `translateY(${flecha}px)`}} fill="none" stroke="#fff" strokeWidth={3.2} strokeLinecap="round" strokeLinejoin="round">
					<path d="M12 4v15M5.5 12.5L12 19l6.5-6.5" />
				</svg>
				<div style={{position: 'absolute', top: 0, bottom: 0, width: '35%', left: 0, transform: `translateX(${-120 + ciclo * 420}%) skewX(-20deg)`,
					background: 'linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.45) 50%, rgba(255,255,255,0) 100%)'}} />
			</div>
		</div>
	);
};
