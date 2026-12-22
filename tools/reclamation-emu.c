/* reclamation-emu: a headless GBA emulator driven by a line protocol on stdin.
 * Built on mGBA's core library. Every command answers one line on stdout,
 * starting "ok" or "err". Lines starting with '#' and blank lines are ignored.
 *
 *   frames N                 run N frames
 *   press KEYS [H] [R]       hold KEYS for H frames (default 4), then release for R (default 12)
 *   hold KEYS | release KEYS|all
 *   until ADDR SIZE VALUE MAX   run frames until the SIZE-byte value at ADDR == VALUE (max MAX frames)
 *   shot PATH                write the screen as a PNG
 *   record PATH [EVERY] | record stop   record every EVERY-th frame to PATH.rgb and the sound to PATH.pcm
 *   read ADDR LEN            hex dump of LEN bytes
 *   r8|r16|r32 ADDR          read one value (decimal and hex)
 *   w8|w16|w32 ADDR VALUE    write one value
 *   savestate PATH | loadstate PATH
 *   savedata PATH            write the cartridge save (.sav)
 *   reset | frame | quit
 * KEYS is a '+'-joined list of A B SELECT START RIGHT LEFT UP DOWN R L.
 * Numbers accept 0x hex.
 */
#include <mgba/flags.h>
#include <mgba/core/core.h>
#include <mgba/core/serialize.h>
#include <mgba/core/config.h>
#include <mgba/core/log.h>
#include <mgba/core/blip_buf.h>
#include <stdarg.h>
#include <mgba-util/png-io.h>
#include <mgba-util/vfs.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <fcntl.h>

static struct mCore* core;
static color_t* video;
static unsigned vw, vh;
static uint32_t held;

static const char* const KEY_NAMES[] = { "A", "B", "SELECT", "START", "RIGHT", "LEFT", "UP", "DOWN", "R", "L" };

static long num(const char* s) { return s ? strtol(s, NULL, 0) : 0; }

static int parseKeys(const char* s, uint32_t* out) {
	char buf[128];
	*out = 0;
	if (!s) return 0;
	snprintf(buf, sizeof(buf), "%s", s);
	for (char* t = strtok(buf, "+,"); t; t = strtok(NULL, "+,")) {
		int found = 0;
		for (int i = 0; i < 10; ++i) {
			if (!strcasecmp(t, KEY_NAMES[i])) { *out |= 1u << i; found = 1; }
		}
		if (!strcasecmp(t, "all")) { *out = 0x3FF; found = 1; }
		if (!found) return 0;
	}
	return 1;
}

/* Recording: every EVERY-th frame's pixels go to PATH.rgb (240x160, 4 bytes a pixel, rows of
 * the screen only), and all the sound to PATH.pcm (16-bit stereo at RECORD_RATE Hz). */
#define RECORD_RATE 48000
static FILE *recVideo, *recAudio;
static long recEvery, recCount, recFrames, recSamples;

static void recordFrame(void) {
	if (recCount++ % recEvery == 0) {
		for (unsigned y = 0; y < vh; ++y) fwrite(video + y * 256, sizeof(color_t), vw, recVideo);
		++recFrames;
	}
	static short buf[4096 * 2];
	blip_t *left = core->getAudioChannel(core, 0), *right = core->getAudioChannel(core, 1);
	int avail;
	while ((avail = blip_samples_avail(left)) > 0) {
		if (avail > 4096) avail = 4096;
		blip_read_samples(left, buf, avail, 1);
		blip_read_samples(right, buf + 1, avail, 1);
		fwrite(buf, sizeof(short) * 2, avail, recAudio);
		recSamples += avail;
	}
}

static void runFrames(long n) {
	for (long i = 0; i < n; ++i) {
		core->setKeys(core, held);
		core->runFrame(core);
		if (recVideo) recordFrame();
	}
}

static uint32_t readSized(uint32_t addr, int size) {
	if (size == 1) return core->busRead8(core, addr);
	if (size == 2) return core->busRead16(core, addr);
	return core->busRead32(core, addr);
}

static int writePng(const char* path) {
	struct VFile* vf = VFileOpen(path, O_CREAT | O_TRUNC | O_WRONLY);
	if (!vf) return 0;
	png_structp png = PNGWriteOpen(vf);
	png_infop info = PNGWriteHeader(png, vw, vh);
	int ok = PNGWritePixels(png, vw, vh, 256, video);
	PNGWriteClose(png, info);
	vf->close(vf);
	return ok;
}

static void command(char* line) {
	char* argv[8] = { 0 };
	int argc = 0;
	for (char* t = strtok(line, " \t\r\n"); t && argc < 8; t = strtok(NULL, " \t\r\n")) argv[argc++] = t;
	if (!argc || argv[0][0] == '#') return;
	const char* c = argv[0];
	uint32_t keys;

	if (!strcmp(c, "frames")) {
		runFrames(num(argv[1]));
		printf("ok frame=%u\n", core->frameCounter(core));
	} else if (!strcmp(c, "press")) {
		if (!parseKeys(argv[1], &keys)) { printf("err bad keys\n"); return; }
		long h = argc > 2 ? num(argv[2]) : 4, r = argc > 3 ? num(argv[3]) : 12;
		uint32_t before = held;
		held |= keys; runFrames(h);
		held = before & ~keys; runFrames(r);
		printf("ok frame=%u\n", core->frameCounter(core));
	} else if (!strcmp(c, "hold")) {
		if (!parseKeys(argv[1], &keys)) { printf("err bad keys\n"); return; }
		held |= keys; printf("ok held=0x%x\n", held);
	} else if (!strcmp(c, "release")) {
		if (!parseKeys(argv[1], &keys)) { printf("err bad keys\n"); return; }
		held &= ~keys; printf("ok held=0x%x\n", held);
	} else if (!strcmp(c, "until")) {
		uint32_t addr = num(argv[1]); int size = num(argv[2]); uint32_t want = num(argv[3]); long max = num(argv[4]);
		long i;
		for (i = 0; i < max && readSized(addr, size) != want; ++i) runFrames(1);
		if (readSized(addr, size) == want) printf("ok after=%ld\n", i);
		else printf("err timeout value=0x%x\n", readSized(addr, size));
	} else if (!strcmp(c, "record") && argc > 1 && !strcmp(argv[1], "stop")) {
		if (!recVideo) { printf("err not recording\n"); return; }
		fclose(recVideo); fclose(recAudio); recVideo = recAudio = NULL;
		printf("ok frames=%ld samples=%ld\n", recFrames, recSamples);
	} else if (!strcmp(c, "record") && argc > 1) {
		char path[1024];
		recEvery = argc > 2 ? num(argv[2]) : 1;
		if (recEvery < 1) recEvery = 1;
		snprintf(path, sizeof(path), "%s.rgb", argv[1]); recVideo = fopen(path, "wb");
		snprintf(path, sizeof(path), "%s.pcm", argv[1]); recAudio = fopen(path, "wb");
		if (!recVideo || !recAudio) { printf("err cannot write\n"); return; }
		for (int ch = 0; ch < 2; ++ch) {
			blip_set_rates(core->getAudioChannel(core, ch), core->frequency(core), RECORD_RATE);
			blip_clear(core->getAudioChannel(core, ch));
		}
		recCount = recFrames = recSamples = 0;
		printf("ok rate=%d\n", RECORD_RATE);
	} else if (!strcmp(c, "shot")) {
		printf(writePng(argv[1]) ? "ok\n" : "err cannot write\n");
	} else if (!strcmp(c, "read")) {
		uint32_t addr = num(argv[1]); long n = num(argv[2]);
		printf("ok ");
		for (long i = 0; i < n; ++i) printf("%02x", core->busRead8(core, addr + i));
		printf("\n");
	} else if (!strcmp(c, "r8") || !strcmp(c, "r16") || !strcmp(c, "r32")) {
		uint32_t v = readSized(num(argv[1]), c[1] == '8' ? 1 : c[1] == '1' ? 2 : 4);
		printf("ok %u 0x%x\n", v, v);
	} else if (!strcmp(c, "w8") || !strcmp(c, "w16") || !strcmp(c, "w32")) {
		uint32_t a = num(argv[1]), v = num(argv[2]);
		if (c[1] == '8') core->busWrite8(core, a, v);
		else if (c[1] == '1') core->busWrite16(core, a, v);
		else core->busWrite32(core, a, v);
		printf("ok\n");
	} else if (!strcmp(c, "savestate") || !strcmp(c, "loadstate")) {
		int save = c[0] == 's';
		struct VFile* vf = VFileOpen(argv[1], save ? (O_CREAT | O_TRUNC | O_RDWR) : O_RDONLY);
		if (!vf) { printf("err cannot open\n"); return; }
		int ok = save ? mCoreSaveStateNamed(core, vf, SAVESTATE_SAVEDATA) : mCoreLoadStateNamed(core, vf, SAVESTATE_SAVEDATA);
		vf->close(vf);
		printf(ok ? "ok\n" : "err state failed\n");
	} else if (!strcmp(c, "savedata")) {
		void* sram = NULL;
		size_t size = core->savedataClone(core, &sram);
		FILE* f = fopen(argv[1], "wb");
		if (!f) { printf("err cannot write\n"); free(sram); return; }
		fwrite(sram, 1, size, f); fclose(f); free(sram);
		printf("ok size=%zu\n", size);
	} else if (!strcmp(c, "reset")) {
		core->reset(core); held = 0; printf("ok\n");
	} else if (!strcmp(c, "frame")) {
		printf("ok %u\n", core->frameCounter(core));
	} else if (!strcmp(c, "quit")) {
		printf("ok\n"); fflush(stdout); exit(0);
	} else {
		printf("err unknown command %s\n", c);
	}
}

static void quietLog(struct mLogger* l, int category, enum mLogLevel level, const char* format, va_list args) {
	(void) l; (void) category;
	if (getenv("RECLAMATION_EMU_LOG") || level & mLOG_FATAL) { vfprintf(stderr, format, args); fputc('\n', stderr); }
}
static struct mLogger sQuietLogger = { .log = quietLog };

int main(int argc, char** argv) {
	mLogSetDefaultLogger(&sQuietLogger);
	if (argc < 2) { fprintf(stderr, "usage: reclamation-emu ROM [SAV]\n"); return 1; }
	core = mCoreFind(argv[1]);
	if (!core) { fprintf(stderr, "not a ROM: %s\n", argv[1]); return 1; }
	core->init(core);
	mCoreInitConfig(core, NULL);
	core->desiredVideoDimensions(core, &vw, &vh);
	video = calloc(256 * 256, sizeof(color_t));
	core->setVideoBuffer(core, video, 256);
	core->setAudioBufferSize(core, 2048);
	if (!mCoreLoadFile(core, argv[1])) { fprintf(stderr, "cannot load %s\n", argv[1]); return 1; }
	core->reset(core);
	if (argc > 2) {
		/* Load a .sav into memory only: the file itself is never written. */
		FILE* f = fopen(argv[2], "rb");
		if (!f) { fprintf(stderr, "cannot open save %s\n", argv[2]); return 1; }
		static uint8_t buf[0x20000];
		size_t n = fread(buf, 1, sizeof(buf), f);
		fclose(f);
		core->savedataRestore(core, buf, n, false);
		core->reset(core);
	}
	setvbuf(stdout, NULL, _IOLBF, 0);
	printf("ok ready %ux%u\n", vw, vh);
	char line[1024];
	while (fgets(line, sizeof(line), stdin)) command(line);
	return 0;
}
