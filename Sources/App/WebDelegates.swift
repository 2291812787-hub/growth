import WebKit

extension WebModel: WKNavigationDelegate {
    func webView(_ webView: WKWebView,
                 didFinish navigation: WKNavigation!) {
        DispatchQueue.main.async {
            self.offline = false
            self.loadProgressDone()
        }
        readUpdatedDate()
    }

    func webView(_ webView: WKWebView,
                 didFail navigation: WKNavigation!, withError error: Error) {
        handleFailure(error)
    }

    func webView(_ webView: WKWebView,
                 didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        handleFailure(error)
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        // 内存吃紧时 WebKit 会杀掉内容进程，整页变白。
        // 这是 iOS 上最容易被误判成"App 崩了"的情况，直接重载。
        webView.reload()
    }

    private func handleFailure(_ error: Error) {
        let ns = error as NSError
        // 取消（用户切页面、我们自己 reload）不算失败
        guard !(ns.domain == NSURLErrorDomain && ns.code == NSURLErrorCancelled) else { return }
        DispatchQueue.main.async { self.offline = true }
    }

    private func loadProgressDone() {
        progress = 1
        isLoading = false
    }
}

extension WebModel: WKUIDelegate {
    /// 页面里没有 target=_blank，但图片和可能的导出链接以后可能会加。
    /// 默认 WKWebView 对 _blank 是什么都不做 —— 点了没反应，最难查。
    func webView(_ webView: WKWebView,
                 createWebViewWith configuration: WKWebViewConfiguration,
                 for navigationAction: WKNavigationAction,
                 windowFeatures: WKWindowFeatures) -> WKWebView? {
        if navigationAction.targetFrame == nil {
            webView.load(navigationAction.request)
        }
        return nil
    }
}