import AVFoundation
import Vision

// Decode the local plate once and send grayscale person masks to stdout.
func extract(_ path: String) throws {
    let clip = AVURLAsset(url: URL(fileURLWithPath: path))
    guard let v = clip.tracks(withMediaType: .video).first else { throw CocoaError(.fileReadCorruptFile) }
    let reader = try AVAssetReader(asset: clip)
    let output = AVAssetReaderTrackOutput(track: v, outputSettings: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA
    ])
    reader.add(output)
    let person = VNGenerateForegroundInstanceMaskRequest()
    let sequence = VNSequenceRequestHandler()
    let stdout = FileHandle.standardOutput
    guard reader.startReading() else { throw reader.error! }
    while let sample = output.copyNextSampleBuffer() {
        try autoreleasepool {
            let pb = CMSampleBufferGetImageBuffer(sample)!
            try sequence.perform([person], on: pb)
            guard let obs = person.results?.first, !obs.allInstances.isEmpty else {
                stdout.write(Data("P5\n1 1\n255\n".utf8))
                stdout.write(Data([0]))
                return
            }
            let mask = try obs.generateMask(forInstances: obs.allInstances)
            CVPixelBufferLockBaseAddress(mask, .readOnly)
            defer { CVPixelBufferUnlockBaseAddress(mask, .readOnly) }
            let w = CVPixelBufferGetWidth(mask), h = CVPixelBufferGetHeight(mask)
            let stride = CVPixelBufferGetBytesPerRow(mask)
            let start = CVPixelBufferGetBaseAddress(mask)!
            stdout.write(Data("P5\n\(w) \(h)\n255\n".utf8))
            guard CVPixelBufferGetPixelFormatType(mask) == kCVPixelFormatType_OneComponent32Float else { print("unsupported"); exit(2) }
            for row in 0..<h {
                let fp = start.advanced(by:row*stride).assumingMemoryBound(to: Float32.self)
                let mm = (0..<w).map { off in UInt8(min(max(0, fp[off]*255),255)) }
                stdout.write(Data(mm))
            }
        }
    }
    if reader.status == .failed { throw reader.error! }
}
guard CommandLine.arguments.count == 2 else {
    FileHandle.standardError.write(Data("Usage: foreground clip.mp4\n".utf8))
    exit(2)
}
try extract(CommandLine.arguments[1])
