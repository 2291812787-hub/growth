import Foundation

/// 站点地址。换域名只改这一行。
enum Site {
    static let url = URL(string: "https://qls2026.github.io/students-2026/")!

    /// 同域资源走缓存。GitHub Pages 有 ETag，304 校验通过即可复用。
    static let cacheableHost = "qls2026.github.io"

    static let displayName = "数学成长记"
}