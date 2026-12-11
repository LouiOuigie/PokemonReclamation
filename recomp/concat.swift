// concat: join MP4 clips, one after another, into one MP4 (video and sound).
//   concat OUT.mp4 A.mp4 B.mp4 ...
// The clips should have the same picture size (the first one's is used). Built and run by
// `recomp/clip.py join`; uses only macOS's AVFoundation, like tools/tbd-mp4.swift.
import AVFoundation
import Foundation

let a = CommandLine.arguments
let out = URL(fileURLWithPath: a[1])
let composition = AVMutableComposition()
let video = composition.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!
let audio = composition.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
var at = CMTime.zero
let done = DispatchSemaphore(value: 0)

Task {
    for path in a[2...] {
        let asset = AVURLAsset(url: URL(fileURLWithPath: path))
        let duration = try await asset.load(.duration)
        let range = CMTimeRange(start: .zero, duration: duration)
        if let track = try await asset.loadTracks(withMediaType: .video).first {
            try video.insertTimeRange(range, of: track, at: at)
        }
        if let track = try await asset.loadTracks(withMediaType: .audio).first {
            try audio.insertTimeRange(range, of: track, at: at)
        }
        at = at + duration
    }
    try? FileManager.default.removeItem(at: out)
    let export = AVAssetExportSession(asset: composition, presetName: AVAssetExportPresetHighestQuality)!
    export.outputURL = out
    export.outputFileType = .mp4
    await export.export()
    if export.status != .completed {
        FileHandle.standardError.write("concat failed: \(String(describing: export.error))\n".data(using: .utf8)!)
        exit(1)
    }
    print(out.path, String(format: "%.1f s", at.seconds))
    done.signal()
}
done.wait()
