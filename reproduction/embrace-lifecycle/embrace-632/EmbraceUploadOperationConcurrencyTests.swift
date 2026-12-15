// Reviewer-derived concurrent test for embrace-apple-sdk #632. NOT part of the report's
// reproduction and NOT an upstream file.
//
// The PR's own test cancels after the operation has succeeded (sequential). This test instead
// overlaps cancel() with the delivery of the HTTP response: a gated URLProtocol holds the response,
// then two threads are released at a shared timestamp, one delivering the response and one calling
// cancel() after a swept delay (0...975 microseconds). Invariant: the completion closure fires
// exactly once per operation.
//
// Limits: timing is best effort (the delay sweep is a scan, not a proof of coverage), and the
// post-join settle wait is a fixed few milliseconds, so late duplicate completions are a lower bound.
import XCTest

@testable import EmbraceUploadInternal

private final class GatedProtocol: URLProtocol {
    private static let lock = NSLock()
    private static var current: GatedProtocol?
    private static var loadingStarted = DispatchSemaphore(value: 0)

    static func reset() {
        lock.lock(); current = nil; lock.unlock()
        loadingStarted = DispatchSemaphore(value: 0)
    }
    static func waitForLoading(timeout: TimeInterval) -> Bool {
        loadingStarted.wait(timeout: .now() + timeout) == .success
    }
    static func releaseResponse() {
        lock.lock(); let p = current; lock.unlock()
        p?.deliver()
    }

    override class func canInit(with request: URLRequest) -> Bool { true }
    override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }
    override func startLoading() {
        Self.lock.lock(); Self.current = self; Self.lock.unlock()
        Self.loadingStarted.signal()
    }
    override func stopLoading() {}

    private func deliver() {
        guard let url = request.url,
            let response = HTTPURLResponse(url: url, statusCode: 200, httpVersion: nil, headerFields: nil)
        else { return }
        client?.urlProtocol(self, didReceive: response, cacheStoragePolicy: .notAllowed)
        client?.urlProtocol(self, didLoad: Data())
        client?.urlProtocolDidFinishLoading(self)
    }
}

private func spin(until deadline: UInt64) {
    while DispatchTime.now().uptimeNanoseconds < deadline {}
}

class EmbraceUploadOperationConcurrencyTests: XCTestCase {

    func test_completionFiresExactlyOnce_whenCancelOverlapsResponse() throws {
        let config = URLSessionConfiguration.ephemeral
        config.protocolClasses = [GatedProtocol.self]
        let session = URLSession(configuration: config)
        let queue = DispatchQueue(label: "embrace.replay.queue")
        let options = EmbraceUpload.MetadataOptions(apiKey: "apiKey", userAgent: "userAgent", deviceId: "12345678")
        let url = URL(string: "https://example.invalid/upload")!

        let iterations = 3000
        var single = 0, doubles = 0, lost = 0
        var doubleDelaysMicros = [Int]()
        var outcomeKinds = [String: Int]()

        for i in 0..<iterations {
            GatedProtocol.reset()
            let resultsLock = NSLock()
            var results = [String]()

            let operation = EmbraceUploadOperation(
                urlSession: session,
                queue: queue,
                metadataOptions: options,
                endpoint: url,
                identifier: "id-\(i)",
                data: Data(),
                retryCount: 0,
                exponentialBackoffBehavior: .init(),
                attemptCount: 0
            ) { result, _ in
                resultsLock.lock(); results.append("\(result)"); resultsLock.unlock()
            }

            operation.start()
            guard GatedProtocol.waitForLoading(timeout: 5) else {
                XCTFail("request never reached the gated protocol (iteration \(i))")
                return
            }

            let delayMicros = (i % 40) * 25
            let t0 = DispatchTime.now().uptimeNanoseconds + 1_000_000
            let group = DispatchGroup()
            DispatchQueue.global(qos: .userInteractive).async(group: group) {
                spin(until: t0)
                GatedProtocol.releaseResponse()
            }
            DispatchQueue.global(qos: .userInteractive).async(group: group) {
                spin(until: t0 + UInt64(delayMicros) * 1_000)
                operation.cancel()
            }
            group.wait()
            Thread.sleep(forTimeInterval: 0.005)  // let a late completion handler land

            resultsLock.lock(); let seen = results; resultsLock.unlock()
            outcomeKinds[seen.joined(separator: ">"), default: 0] += 1
            switch seen.count {
            case 1: single += 1
            case 0: lost += 1
            default:
                doubles += 1
                doubleDelaysMicros.append(delayMicros)
            }
        }

        let histogram = outcomeKinds.sorted { $0.key < $1.key }.map { "\($0.key)=\($0.value)" }.joined(separator: " ")
        print("REPLAY-RESULT iterations=\(iterations) single=\(single) double=\(doubles) lost=\(lost)")
        print("REPLAY-OUTCOMES \(histogram)")
        if let lo = doubleDelaysMicros.min(), let hi = doubleDelaysMicros.max() {
            print("REPLAY-DOUBLE-DELAY-RANGE-US \(lo)...\(hi)")
        }
        XCTAssertEqual(doubles, 0, "completion fired more than once in \(doubles) of \(iterations) iterations")
        XCTAssertEqual(lost, 0, "completion never fired in \(lost) of \(iterations) iterations")
    }
}
