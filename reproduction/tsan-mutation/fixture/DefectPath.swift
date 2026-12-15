// Concurrent cancel()/setTask() driver for the CancellationDownloadTask component copy (Kingfisher 77173fa0).
// Invariant: after cancel() and setTask() have both returned, the underlying task must be cancelled.
// Two threads run the two calls at the same time through concurrentPerform; the schedule is not forced to a single order.
import XCTest
@testable import Kingfisher

final class DefectPath: XCTestCase {
    func testConcurrentCancelAndAttach() async {
        let n = 2000
        var lost = 0
        for _ in 0..<n {
            let underlying = Task<Void, Never> { }
            let task = DownloadTask(providerTask: underlying)
            let bridge = CancellationDownloadTask()
            DispatchQueue.concurrentPerform(iterations: 2) { i in
                if i == 0 { bridge.cancel() } else { bridge.setTask(task) }
            }
            if !underlying.isCancelled { lost += 1 }
            underlying.cancel()
            await underlying.value
        }
        print("REPLAY-DEFECT lostCancellations=\(lost)/\(n)")
    }
}
