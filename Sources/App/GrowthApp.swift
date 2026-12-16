import SwiftUI
import WebKit

/// 站点地址。换域名只改这一行。
enum Site {
    static let url = URL(string: "https://qls2026.github.io/students-2026/")!

    /// 同域图片也走离线缓存。GitHub Pages 走 CDN，缓存头可用。
    static let cacheableHost = "qls2026.github.io"
}

@main
struct GrowthApp: App {
    @StateObject private var model = WebModel()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(model)
        }
    }
}