// The missing-poster maker: draws the poster as you type, then saves it as a picture.
import { save } from './save.js';

const form = document.querySelector('#maker');
const fields = form.elements;
const canvas = document.querySelector('#poster-preview');
const status = document.querySelector('#poster-status');
const ink = canvas.getContext('2d');
/** @type {ImageBitmap | undefined} */
let photo;

const EXAMPLE = {
	name: 'Blaze',
	species: 'Charizard',
	level: '75',
	memory: 'Afraid of nothing except running out of Flamethrower.',
};
const examplePhoto = new Image();
examplePhoto.src = 'media/missing-blaze.webp';

/** Writes one line across the poster, as large as fits. */
function fit(/** @type {string} */ text, /** @type {number} */ y, /** @type {number} */ width, /** @type {number} */ largest, /** @type {string} */ font, weight = 400) {
	ink.font = `${weight} ${largest}px ${font}`;
	const size = Math.min(largest, largest * width / ink.measureText(text).width);
	ink.font = `${weight} ${size}px ${font}`;
	ink.fillText(text, canvas.width / 2, y);
}

function paragraph(/** @type {string} */ text, /** @type {number} */ y, /** @type {number} */ width, /** @type {number} */ lineHeight) {
	let line = '';
	for (const word of text.split(/\s+/)) {
		const longer = line ? `${line} ${word}` : word;
		if (line && ink.measureText(longer).width > width) {
			ink.fillText(line, canvas.width / 2, y);
			y += lineHeight;
			line = word;
		} else {
			line = longer;
		}
	}
	ink.fillText(line, canvas.width / 2, y);
}

function picture() {
	const frame = { x: 243, y: 320, width: 594, height: 500 };
	const empty = !fields.name.value && !fields.species.value;
	const image = photo ?? (empty && examplePhoto.complete && examplePhoto.naturalWidth ? examplePhoto : undefined);
	ink.fillStyle = 'oklch(91% 0.03 300)';
	ink.fillRect(frame.x, frame.y, frame.width, frame.height);
	if (image) {
		const scale = Math.max(frame.width / image.width, frame.height / image.height);
		const width = frame.width / scale;
		const height = frame.height / scale;
		// Small pictures are game screenshots: keep their pixels sharp.
		ink.imageSmoothingEnabled = image.width > 480;
		ink.drawImage(image, (image.width - width) / 2, (image.height - height) / 2, width, height, frame.x, frame.y, frame.width, frame.height);
	} else {
		ink.fillStyle = 'oklch(52% 0.06 300)';
		ink.font = '700 44px "Zen Maru Gothic"';
		ink.fillText('No picture', canvas.width / 2, frame.y + frame.height / 2 - 12);
		ink.fillText('Never held still', canvas.width / 2, frame.y + frame.height / 2 + 48);
	}
	ink.lineWidth = 10;
	ink.strokeStyle = 'black';
	ink.strokeRect(frame.x, frame.y, frame.width, frame.height);
}

function draw() {
	const empty = !fields.name.value && !fields.species.value;
	const name = fields.name.value || (empty ? EXAMPLE.name : '');
	const species = fields.species.value || (empty ? EXAMPLE.species : 'Pokémon');
	const level = fields.level.value || (empty ? EXAMPLE.level : '');
	const memory = fields.memory.value || (empty ? EXAMPLE.memory : '');

	ink.fillStyle = 'white';
	ink.fillRect(0, 0, canvas.width, canvas.height);
	ink.textAlign = 'center';
	picture();
	ink.fillStyle = 'black';
	fit('Missing', 270, 940, 300, '"Dela Gothic One"');
	fit(name, 965, 920, 140, '"Dela Gothic One"');
	fit(level ? `${species}, level ${level}` : species, 1045, 920, 56, '"Zen Maru Gothic"', 700);
	ink.font = '500 46px "Zen Maru Gothic"';
	paragraph(memory, 1125, 880, 60);
	ink.font = '700 34px "Zen Maru Gothic"';
	ink.fillText('Last seen leaving Vermilion Harbor. Pokémon Reclamation', canvas.width / 2, 1310);
}

fields.photo.addEventListener('change', async () => {
	const [file] = fields.photo.files;
	photo = undefined;
	status.textContent = '';
	if (file) {
		try {
			photo = await createImageBitmap(file);
		} catch {
			status.textContent = 'That picture couldn’t be opened. Try a PNG or a JPEG.';
		}
	}
	draw();
});
form.addEventListener('input', draw);
form.addEventListener('submit', event => {
	event.preventDefault();
	canvas.toBlob(async blob => {
		await save(blob, `missing-${fields.name.value.trim().toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-')}.png`);
		status.textContent = 'Saved. We hope someone’s seen them.';
	});
});

examplePhoto.addEventListener('load', draw);
Promise.all(['1em "Dela Gothic One"', '500 1em "Zen Maru Gothic"', '700 1em "Zen Maru Gothic"'].map(font => document.fonts.load(font))).then(draw);
