// Reviewer-derived concurrent probe for embrace-apple-sdk #450 (NOT part of the report's reproduction).
// Hypothesis: after #450, SessionController reads a snapshot of session state outside `lock`, acts inside it,
// and publishes afterwards, so overlapping lifecycle calls can double-end a session or resurrect an ended one.
import EmbraceCommonInternal
import EmbraceConfigInternal
import EmbraceStorageInternal
import EmbraceUploadInternal
import TestSupport
import XCTest

@testable import EmbraceCore

private final class CountingUploader: SessionUploader {
    private let l = NSLock()
    private var ids: [String] = []
    func uploadSession(_ session: EmbraceSession, storage: EmbraceStorage, upload: EmbraceUpload) {
        l.lock(); ids.append(session.traceId); l.unlock()
    }
    var counts: [String: Int] { l.lock(); defer { l.unlock() }
        return ids.reduce(into: [:]) { $0[$1, default: 0] += 1 } }
}

final class SessionControllerSnapshotRaceTests: XCTestCase {
    let iterations = 300
    var storage: EmbraceStorage!
    var upload: EmbraceUpload!
    let sdk = MockEmbraceSDKStateProvider()
    // OTEL-DECL

    override func setUpWithError() throws {
        let c = URLSessionConfiguration.ephemeral
        c.protocolClasses = [EmbraceHTTPMock.self]
        upload = try EmbraceUpload(
            options: EmbraceUpload.Options(
                endpoints: EmbraceUpload.EndpointOptions(spansURL: URL(string: "https://x.invalid/s")!, logsURL: URL(string: "https://x.invalid/l")!, attachmentsURL: URL(string: "https://x.invalid/a")!),
                cache: EmbraceUpload.CacheOptions(storageMechanism: .inMemory(name: testName), enableBackgroundTasks: false),
                metadata: EmbraceUpload.MetadataOptions(apiKey: "k", userAgent: "u", deviceId: "12345678"),
                redundancy: EmbraceUpload.RedundancyOptions(automaticRetryCount: 0),
                urlSessionConfiguration: c),
            logger: MockLogger(), queue: .main)
        storage = try EmbraceStorage.createInMemoryDb()
        sdk.isEnabled = true
    }

    private func make() -> (SessionController, CountingUploader) {
        let u = CountingUploader()
        let c = SessionController(storage: storage, upload: upload, uploader: u, config: nil)
        c.sdkStateProvider = sdk
        // OTEL-HOOK
        return (c, u)
    }

    // A: two overlapping endSession calls on one session. Expect <=1 upload per session id.
    func test_A_overlappingEndSession() {
        var doubled = 0; var notStarted = 0
        for _ in 0..<iterations {
            let (c, u) = make()
            if c.startSession(state: .foreground) == nil { notStarted += 1 }
            DispatchQueue.concurrentPerform(iterations: 2) { _ in c.endSession() }
            c.queue.sync {}
            doubled += u.counts.values.filter { $0 > 1 }.count
        }
        print("REPLAY-450 A doubleUploads=\(doubled)/\(iterations) notStarted=\(notStarted)")
    }

    // B: heartbeat update racing endSession. After both, currentSession must be nil.
    func test_B_heartbeatVsEnd() {
        var resurrected = 0; var notStarted = 0
        for _ in 0..<iterations {
            let (c, _) = make()
            if c.startSession(state: .foreground) == nil { notStarted += 1 }
            DispatchQueue.concurrentPerform(iterations: 2) { i in
                if i == 0 { c.endSession() } else { c.update(heartbeat: Date()) }
            }
            if c.currentSession != nil { resurrected += 1 }
        }
        print("REPLAY-450 B resurrected=\(resurrected)/\(iterations) notStarted=\(notStarted)")
    }

    // C: two overlapping startSession calls. Each session id should be uploaded at most once,
    // and exactly one session should be current afterwards.
    func test_C_overlappingStart() {
        var doubled = 0; var notStarted = 0; var sample = ""
        for i in 0..<iterations {
            let (c, u) = make()
            if c.startSession(state: .foreground) == nil { notStarted += 1 }
            DispatchQueue.concurrentPerform(iterations: 2) { _ in c.startSession(state: .foreground) }
            c.queue.sync {}
            doubled += u.counts.values.filter { $0 > 1 }.count
            if i == 0 { sample = "\(Array(u.counts.values).sorted())" }
        }
        print("REPLAY-450 C doubleUploads=\(doubled)/\(iterations) notStarted=\(notStarted) firstIterCounts=\(sample)")
    }

    // D: do overlapping starts leave a started part that is never ended? After S0, two overlapping starts, then one endSession,
    // every stored part should have an end time. A part with endTime == nil was started and persisted but is no longer reachable.
    func test_D_overlappingStartOrphanedPart() {
        var iterationsWithOpenPart = 0; var openParts = 0; var notStarted = 0; var sample = ""
        for i in 0..<iterations {
            let (c, _) = make()
            let before = Set(storage.fetchAllSessions().map { $0.traceId })
            if c.startSession(state: .foreground) == nil { notStarted += 1 }
            DispatchQueue.concurrentPerform(iterations: 2) { _ in c.startSession(state: .foreground) }
            c.queue.sync {}
            _ = c.endSession()
            c.queue.sync {}
            let mine = storage.fetchAllSessions().filter { !before.contains($0.traceId) }
            let open = mine.filter { $0.endTime == nil }.count
            if open > 0 { iterationsWithOpenPart += 1 }
            openParts += open
            if i == 0 { sample = "parts=\(mine.count) open=\(open)" }
        }
        print("REPLAY-450 D iterationsWithOpenPart=\(iterationsWithOpenPart)/\(iterations) openParts=\(openParts) notStarted=\(notStarted) firstIter=\(sample)")
    }
}
