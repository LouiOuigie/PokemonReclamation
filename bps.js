// Reads and applies BPS patches.
// The format: https://github.com/Alcaro/Flips/blob/master/bps_spec.md

const crcTable = Uint32Array.from({ length: 256 }, (_, n) => {
	for (let bit = 0; bit < 8; bit++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1;
	return n;
});

/** @param {Uint8Array} bytes */
export function crc32(bytes) {
	let crc = ~0;
	for (const byte of bytes) crc = crcTable[(crc ^ byte) & 0xff] ^ (crc >>> 8);
	return ~crc >>> 0;
}

/** @param {Uint8Array<ArrayBuffer>} patch */
export function checksums(patch) {
	const view = new DataView(patch.buffer, patch.byteLength - 12);
	return { source: view.getUint32(0, true), target: view.getUint32(4, true), patch: view.getUint32(8, true) };
}

/**
 * @param {Uint8Array<ArrayBuffer>} patch
 * @param {Uint8Array} source
 */
export function applyBps(patch, source) {
	const sums = checksums(patch);
	if (crc32(patch.subarray(0, -4)) !== sums.patch) throw new Error('patch-damaged');
	if (crc32(source) !== sums.source) throw new Error('wrong-source');

	let at = 4; // after "BPS1"
	const number = () => {
		let value = 0;
		for (let shift = 1; ; shift *= 128) {
			const byte = patch[at++];
			value += (byte & 0x7f) * shift;
			if (byte & 0x80) return value;
			value += shift * 128;
		}
	};
	const offset = () => {
		const value = number();
		return value % 2 ? -Math.floor(value / 2) : value / 2;
	};

	number(); // the source's size, already covered by its checksum
	const target = new Uint8Array(number());
	const metadataLength = number(); // unused; read first, because reading moves `at`
	at += metadataLength;

	let written = 0;
	let sourceFrom = 0;
	let targetFrom = 0;
	const end = patch.length - 12;
	while (at < end) {
		const command = number();
		const length = Math.floor(command / 4) + 1;
		const until = written + length;
		switch (command % 4) {
			case 0: // the same bytes, in the same place
				target.set(source.subarray(written, until), written);
				break;
			case 1: // new bytes, from the patch
				target.set(patch.subarray(at, at + length), written);
				at += length;
				break;
			case 2: // bytes from elsewhere in FireRed
				sourceFrom += offset();
				target.set(source.subarray(sourceFrom, sourceFrom + length), written);
				sourceFrom += length;
				break;
			case 3: // bytes already written; they may overlap what is being written, so one at a time
				targetFrom += offset();
				for (let i = written; i < until; i++) target[i] = target[targetFrom++];
				break;
		}
		written = until;
	}

	if (crc32(target) !== sums.target) throw new Error('bad-result');
	return target;
}
