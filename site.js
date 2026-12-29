// Motion (clips and moving water) and the clock.

const motionButton = document.querySelector('#motion');
const clips = [...document.querySelectorAll('video[muted]')];
const onScreen = new Set();
let moving = !matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Some browsers refuse to start a clip by themselves, to save power for example. */
function offerControls(/** @type {HTMLVideoElement} */ clip) {
	return (/** @type {DOMException} */ error) => {
		if (error.name === 'NotAllowedError') clip.controls = true;
	};
}

function playVisibleClips() {
	for (const clip of clips) {
		if (moving && onScreen.has(clip)) clip.play().catch(offerControls(clip));
		else clip.pause();
	}
}

function setMoving(/** @type {boolean} */ value) {
	moving = value;
	document.documentElement.dataset.motion = moving ? 'on' : 'off';
	motionButton.title = motionButton.ariaLabel = moving ? 'Pause motion' : 'Play motion';
	for (const clip of clips) clip.controls = !moving;
	playVisibleClips();
}

const watcher = new IntersectionObserver(entries => {
	for (const { target, isIntersecting } of entries) {
		if (isIntersecting) onScreen.add(target);
		else onScreen.delete(target);
	}
	playVisibleClips();
}, { threshold: 0.4 });
for (const clip of clips) watcher.observe(clip);

motionButton.addEventListener('click', () => setMoving(!moving));
setMoving(moving);

// The game's own table (game/src/field_tint.c): how much red, green and blue reaches the screen,
// out of 32, from each minute of the day. In between, it moves evenly.
const TINTS = [
	[0, 18, 20, 27],
	[240, 18, 20, 27],
	[300, 28, 26, 28],
	[360, 32, 32, 32],
	[1020, 32, 32, 32],
	[1080, 32, 26, 22],
	[1140, 30, 23, 22],
	[1200, 18, 20, 27],
	[1440, 18, 20, 27],
];

function tintAt(/** @type {number} */ minute) {
	const next = TINTS.findIndex(([start]) => start > minute);
	const [from, ...a] = TINTS[next - 1];
	const [to, ...b] = TINTS[next];
	const part = (minute - from) / (to - from);
	return a.map((value, i) => (value + (b[i] - value) * part) / 32);
}

for (const time of document.querySelectorAll('.places time')) {
	const [hour, minute] = time.dateTime.split(':').map(Number);
	time.closest('figure').style.setProperty('--place-tint', `color(srgb ${tintAt(hour * 60 + minute).join(' ')})`);
}

function partOfDay(/** @type {number} */ minute) {
	if (minute < 240 || minute >= 1200) return 'night';
	if (minute < 600) return 'morning';
	return minute < 1020 ? 'day' : 'evening';
}

const hour = document.querySelector('#hour');
const hourText = document.querySelector('#hour-text');
const timeFormat = new Intl.DateTimeFormat('en-US', { hour: 'numeric', minute: '2-digit', timeZone: 'UTC' });

function showHour() {
	const minute = hour.valueAsNumber;
	const part = partOfDay(minute);
	const time = timeFormat.format(minute * 60_000);
	document.documentElement.style.setProperty('--hour-tint', `color(srgb ${tintAt(minute).join(' ')})`);
	hourText.textContent = `${time}, ${part}. Eevee would become ${part === 'night' ? 'Umbreon' : 'Espeon'}.`;
	hour.setAttribute('aria-valuetext', `${time}, ${part}`);
}

hour.addEventListener('input', showHour);
showHour();

// The first time the clock comes into view, the sun sets once by itself. Touching the clock stops it.
const SUNSET = { from: 960, to: 1230, milliseconds: 4500 };
let touched = false;
for (const type of ['pointerdown', 'keydown']) hour.addEventListener(type, () => { touched = true; });

function setSun(/** @type {number} */ started, /** @type {number} */ now) {
	if (touched || !moving) return;
	const part = Math.min(1, (now - started) / SUNSET.milliseconds);
	hour.valueAsNumber = SUNSET.from + (SUNSET.to - SUNSET.from) * part;
	showHour();
	if (part < 1) requestAnimationFrame(later => setSun(started, later));
}

const sunset = new IntersectionObserver(([entry]) => {
	if (!entry.isIntersecting) return;
	sunset.disconnect();
	if (moving && !touched) requestAnimationFrame(now => setSun(now, now));
}, { threshold: 1 });
sunset.observe(hour);
