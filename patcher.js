// Patches the player's own FireRed in this page. Nothing is uploaded.
import { applyBps, checksums, crc32 } from './bps.js';
import { save } from './save.js';

const PATCH_URL = 'patch/PokemonReclamation.bps';
const FIRERED_1_0 = '41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc';
const FIRERED_1_1 = 'dd5945db9b930750cb39d00c84da8571feebf417';

/** @param {Uint8Array} bytes */
async function sha1(bytes) {
	const digest = new Uint8Array(await crypto.subtle.digest('SHA-1', bytes));
	return Array.from(digest, byte => byte.toString(16).padStart(2, '0')).join('');
}

/** Why this file can't be used, in words for the player. Empty when it can. */
async function problemWith(/** @type {File} */ file, /** @type {Uint8Array} */ rom, /** @type {number} */ targetCrc) {
	if (/\.(zip|7z|rar)$/i.test(file.name)) return 'That’s a compressed file. Open it and choose the .gba inside.';
	const code = new TextDecoder().decode(rom.subarray(0xac, 0xb0));
	if (code.startsWith('BPG')) return 'That’s LeafGreen. The patch only fits FireRed.';
	if (!code.startsWith('BPR')) return 'That isn’t Pokémon FireRed. Look for a file that ends in .gba.';
	if (code !== 'BPRE') return 'That’s FireRed in another language. The patch needs the USA version.';

	const hash = await sha1(rom);
	if (hash === FIRERED_1_0) return '';
	if (hash === FIRERED_1_1) return 'That’s FireRed 1.1. It looks the same when you play it, but the patch needs 1.0.';
	if (crc32(rom) === targetCrc) return 'That’s already Pokémon Reclamation. Go ahead and play it.';
	return 'That’s FireRed, but the file has been changed. Choose an untouched copy of version 1.0.';
}

const form = document.querySelector('#patcher');
const input = document.querySelector('#rom');
const drop = document.querySelector('#drop');
const status = document.querySelector('#rom-status');
const button = document.querySelector('#save');
/** @type {Blob | undefined} */
let game;

function say(/** @type {string} */ text, /** @type {'busy' | 'good' | 'bad'} */ mood) {
	status.textContent = text;
	status.dataset.mood = mood;
}

async function choose(/** @type {File} */ file) {
	game = undefined;
	button.disabled = true;
	say('Checking your file…', 'busy');
	try {
		const [rom, response] = await Promise.all([file.arrayBuffer(), fetch(PATCH_URL)]);
		if (!response.ok) throw new Error('no-patch');
		const source = new Uint8Array(rom);
		const patch = new Uint8Array(await response.arrayBuffer());
		const problem = await problemWith(file, source, checksums(patch).target);
		if (problem) return say(problem, 'bad');

		say('That’s the right FireRed. Patching…', 'busy');
		await new Promise(requestAnimationFrame);
		game = new Blob([applyBps(patch, source)], { type: 'application/octet-stream' });
		button.disabled = false;
		say('Ready. Your game is patched and checked.', 'good');
	} catch {
		say('The patch didn’t load properly. Check your connection, then choose your file again.', 'bad');
	}
}

input.addEventListener('change', () => input.files[0] && choose(input.files[0]));
drop.addEventListener('dragover', event => {
	event.preventDefault();
	drop.classList.add('over');
});
drop.addEventListener('dragleave', () => drop.classList.remove('over'));
drop.addEventListener('drop', event => {
	event.preventDefault();
	drop.classList.remove('over');
	const file = event.dataTransfer.files[0];
	if (file) choose(file);
});
form.addEventListener('submit', event => {
	event.preventDefault();
	if (game) save(game, 'Pokemon Reclamation.gba');
});
