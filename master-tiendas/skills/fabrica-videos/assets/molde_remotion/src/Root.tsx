import React from 'react';
import {Composition} from 'remotion';
import {Video} from './Video';
import {FPS, linea} from './lib';

export const Root: React.FC = () => (
	<Composition id="Video" component={Video} durationInFrames={Math.floor(linea().total * FPS) - 1} fps={FPS} width={1080} height={1920} />
);
