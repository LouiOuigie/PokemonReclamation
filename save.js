/** Offers a file made on this page as a download. */
export async function save(/** @type {Blob} */ blob, /** @type {string} */ filename) {
	const link = document.createElement('a');
	link.href = URL.createObjectURL(blob);
	link.download = filename;
	link.click();
	// The browser needs the address until the download has started.
	setTimeout(() => URL.revokeObjectURL(link.href), 60_000);
}
