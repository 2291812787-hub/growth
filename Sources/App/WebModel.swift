import Foundation
import WebKit

/// 持有 WKWebView 生命周期的单例。
///
/// 为什么不用 SwiftUI 的 `UIViewRepresentable` 现建现毁：
/// 它会在界面重建时把 webview 一起丢掉，滚动位置、已加载的页面、
/// 甚至 `const DATA` 里的数据都要重下一次 —— 47 KB，在课堂里信号差的时候很痛。
/// 所以这里让它活在整个 App 生命周期里，由 SwiftUI 外壳挂上去。
final class WebModel: NSObject, ObservableObject {
    @Published var isLoading = false
    @Published var progress: Double = 0
    @Published var title: String = Site.displayName
    @Published var canGoBack = false
    @Published var canGoForward = false
    @Published var offline = false
    @Published var lastLoadedAt: Date?

    /// 缓存友好：GitHub Pages 有 ETag，304 校验通过就能复用本地副本。
    let config: WKWebsiteDataStore = .default()

    private(set) lazy var webView: WKWebView = makeWebView()
    private var observations: [NSKeyValueObservation] = []

    override init() {
        super.init()
        _ = webView // 提前建好，避免第一次上屏时卡
        observe()
    }

    private func makeWebView() -> WKWebView {
        let c = WKWebViewConfiguration()
        c.websiteDataStore = config
        c.allowsInlineMediaPlayback = true
        c.applicationNameForUserAgent = "Growth"
        let wv = WKWebView(frame: .zero, configuration: c)
        wv.allowsBackForwardNavigationGestures = true
        wv.navigationDelegate = self
        wv.uiDelegate = self
        wv.isOpaque = false
        wv.backgroundColor = UIColor(red: 0.969, green: 0.965, blue: 0.953, alpha: 1) // #f7f6f3
        return wv
    }

    private func observe() {
        let wv = webView
        observations = [
            wv.observe(\.isLoading, options: [.new]) { [weak self] w, _ in
                DispatchQueue.main.async { self?.isLoading = w.isLoading }
            },
            wv.observe(\.estimatedProgress, options: [.new]) { [weak self] w, _ in
                DispatchQueue.main.async { self?.progress = w.estimatedProgress }
            },
            wv.observe(\.title, options: [.new]) { [weak self] w, _ in
                DispatchQueue.main.async { self?.title = w.title ?? Site.displayName }
            },
            wv.observe(\.canGoBack, options: [.new]) { [weak self] w, _ in
                DispatchQueue.main.async { self?.canGoBack = w.canGoBack }
            },
            wv.observe(\.canGoForward, options: [.new]) { [weak self] w, _ in
                DispatchQueue.main.async { self?.canGoForward = w.canGoForward }
            },
        ]
    }

    // MARK: - 动作

    func load() {
        var req = URLRequest(url: Site.url)
        // 每次都走条件请求：有更新就拿新的，没有就 304 复用本地
        req.cachePolicy = .useProtocolCachePolicy
        req.timeoutInterval = 20
        webView.load(req)
    }

    /// 下拉刷新。.useProtocolCachePolicy 保证拿到的是最新一版，
    /// 但没变的时候响应体不重传。
    func reload() {
        load()
    }

    /// 微信式下拉：滚动到顶再拉下来才触发。
    /// 直接用原生 UIRefreshControl 会给 scrollView 加一个 60pt 的 inset，
    /// 那个页面的 header 是 sticky 的，inset 会让它错位 —— 所以自己实现。
    func refreshIfAtTop() {
        let sv = webView.scrollView
        guard sv.contentOffset.y <= -sv.adjustedContentInset.top + 1 else { return }
        reload()
    }

    func goBack() { webView.goBack() }
    func goForward() { webView.goForward() }

    /// 当前页面取文字，给原生搜索用。
    func search(_ text: String, completion: @escaping (Bool) -> Void) {
        guard !text.isEmpty else { completion(false); return }
        // 页面的搜索框 id 是 #q，自己也有过滤逻辑。
        // 直接驱动它比另写一套搜索可靠：按钮、超时标记、班级切换都在同一份状态里。
        let js = """
        (function(t){
          var q = document.getElementById('q');
          if (!q) return false;
          q.value = t;
          q.dispatchEvent(new Event('input', {bubbles:true}));
          return true;
        })('\(text.jsEscaped)');
        """
        webView.evaluateJavaScript(js) { r, _ in
            completion((r as? Bool) ?? false)
        }
    }

    func clearSearch() {
        webView.evaluateJavaScript("""
        (function(){
          var q = document.getElementById('q');
          if (q) { q.value=''; q.dispatchEvent(new Event('input',{bubbles:true})); }
          window.scrollTo(0,0);
        })();
        """, completionHandler: nil)
    }

    /// 离线时可用的最后更新时间，读自页面里的 DATA.updated
    func readUpdatedDate() {
        webView.evaluateJavaScript("(window.DATA && window.DATA.updated) || ''") { r, _ in
            guard let s = r as? String, !s.isEmpty else { return }
            DispatchQueue.main.async {
                let f = DateFormatter()
                f.dateFormat = "yyyy-MM-dd"
                f.timeZone = TimeZone(identifier: "Asia/Shanghai")
                self.lastLoadedAt = f.date(from: s)
            }
        }
    }
}

extension String {
    /// 塞进 JS 单引号字符串里的最小转义
    var jsEscaped: String {
        replacingOccurrences(of: "\\", with: "\\\\")
            .replacingOccurrences(of: "'", with: "\\'")
            .replacingOccurrences(of: "\n", with: "\\n")
            .replacingOccurrences(of: "\r", with: "")
            .replacingOccurrences(of: "</", with: "<\\/")
    }
}