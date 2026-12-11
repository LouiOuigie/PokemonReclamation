// tbd-mp4: turn an emulator recording (BASE.rgb frames + BASE.pcm sound, from tbd-emu's
// `record`) into an MP4 with H.264 video and AAC sound, scaled up by whole pixels so the
// pixel art stays crisp. Built and run by `tools/tbd.py emu run ... --video`; uses only
// macOS's own AVFoundation, so nothing has to be downloaded.
//
//   tbd-mp4 BASE WIDTH HEIGHT EVERY SCALE OUT.mp4
//
// EVERY: one recorded frame per EVERY GBA frames. A GBA frame is 280896 cycles of a
// 16777216 Hz clock (about 59.73 per second); the sound is 16-bit stereo at 48000 Hz.
import AVFoundation
import Foundation

let a = CommandLine.arguments
let base = a[1], w = Int(a[2])!, h = Int(a[3])!, every = Int64(a[4])!, scale = Int(a[5])!, out = a[6]
let video = try Data(contentsOf: URL(fileURLWithPath: base + ".rgb"), options: .alwaysMapped) // a long film is several GB
let pcm = try Data(contentsOf: URL(fileURLWithPath: base + ".pcm"))
let frameBytes = w * h * 4, frames = video.count / frameBytes
let W = w * scale, H = h * scale
let rate = 48000

try? FileManager.default.removeItem(atPath: out)
let writer = try AVAssetWriter(outputURL: URL(fileURLWithPath: out), fileType: .mp4)
let vIn = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: W, AVVideoHeightKey: H,
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 6_000_000],
    AVVideoColorPropertiesKey: [AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2,   // say which colours,
                                AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2, // so players
                                AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2]])          // don't guess
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: vIn, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
    kCVPixelBufferWidthKey as String: W, kCVPixelBufferHeightKey as String: H])
let aIn = AVAssetWriterInput(mediaType: .audio, outputSettings: [
    AVFormatIDKey: kAudioFormatMPEG4AAC, AVSampleRateKey: rate, AVNumberOfChannelsKey: 2, AVEncoderBitRateKey: 128_000])
writer.add(vIn)
writer.add(aIn)
writer.startWriting()
writer.startSession(atSourceTime: .zero)

// Video: nearest-neighbour upscaling, RGBX in, BGRA out.
func appendFrame(_ i: Int) {
    var pb: CVPixelBuffer?
    CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &pb)
    let buf = pb!
    CVPixelBufferLockBaseAddress(buf, [])
    let dst = CVPixelBufferGetBaseAddress(buf)!.assumingMemoryBound(to: UInt8.self)
    let stride = CVPixelBufferGetBytesPerRow(buf)
    video.withUnsafeBytes { (raw: UnsafeRawBufferPointer) in
        let src = raw.bindMemory(to: UInt8.self).baseAddress! + i * frameBytes
        for y in 0..<H {
            let row = src + (y / scale) * w * 4, o = dst + y * stride
            for x in 0..<W {
                let p = row + (x / scale) * 4, q = o + x * 4
                q[0] = p[2]; q[1] = p[1]; q[2] = p[0]; q[3] = 255
            }
        }
    }
    CVPixelBufferUnlockBaseAddress(buf, [])
    adaptor.append(buf, withPresentationTime: CMTime(value: Int64(i) * every * 280896, timescale: 16777216))
}

// Sound: the PCM in chunks of 4096 samples.
var asbd = AudioStreamBasicDescription(mSampleRate: Double(rate), mFormatID: kAudioFormatLinearPCM,
    mFormatFlags: kLinearPCMFormatFlagIsSignedInteger | kLinearPCMFormatFlagIsPacked,
    mBytesPerPacket: 4, mFramesPerPacket: 1, mBytesPerFrame: 4, mChannelsPerFrame: 2, mBitsPerChannel: 16, mReserved: 0)
var fmt: CMAudioFormatDescription?
CMAudioFormatDescriptionCreate(allocator: nil, asbd: &asbd, layoutSize: 0, layout: nil,
                               magicCookieSize: 0, magicCookie: nil, extensions: nil, formatDescriptionOut: &fmt)
let samples = pcm.count / 4
func appendSound(_ at: Int) -> Int {
    let n = min(4096, samples - at)
    var block: CMBlockBuffer?
    CMBlockBufferCreateWithMemoryBlock(allocator: nil, memoryBlock: nil, blockLength: n * 4, blockAllocator: nil,
                                       customBlockSource: nil, offsetToData: 0, dataLength: n * 4, flags: 0, blockBufferOut: &block)
    pcm.withUnsafeBytes { (raw: UnsafeRawBufferPointer) in
        _ = CMBlockBufferReplaceDataBytes(with: raw.baseAddress! + at * 4, blockBuffer: block!, offsetIntoDestination: 0, dataLength: n * 4)
    }
    var sb: CMSampleBuffer?
    CMAudioSampleBufferCreateReadyWithPacketDescriptions(allocator: nil, dataBuffer: block!, formatDescription: fmt!,
        sampleCount: n, presentationTimeStamp: CMTime(value: Int64(at), timescale: Int32(rate)),
        packetDescriptions: nil, sampleBufferOut: &sb)
    aIn.append(sb!)
    return n
}

// Prefer time order when both inputs are ready. The writer interleaves the tracks itself;
// waiting for the earlier input can stall while the writer needs data from the other one.
var i = 0, at = 0
while i < frames || at < samples {
    let videoReady = i < frames && vIn.isReadyForMoreMediaData
    let audioReady = at < samples && aIn.isReadyForMoreMediaData
    if !videoReady && !audioReady {
        if writer.status != .writing { break }
        usleep(1000)
        continue
    }
    if videoReady && (!audioReady || Double(Int64(i) * every * 280896) / 16777216 <= Double(at) / Double(rate)) {
        appendFrame(i)
        i += 1
        if i == frames { vIn.markAsFinished() }
    } else {
        at += appendSound(at)
        if at == samples { aIn.markAsFinished() }
    }
}

if writer.status == .writing {
    let done = DispatchSemaphore(value: 0)
    writer.finishWriting { done.signal() }
    done.wait()
}
if writer.status != .completed {
    FileHandle.standardError.write("tbd-mp4: \(writer.error?.localizedDescription ?? "failed")\n".data(using: .utf8)!)
    exit(1)
}
print("\(out) \(frames) frames, \(String(format: "%.1f", Double(samples) / Double(rate))) s")
