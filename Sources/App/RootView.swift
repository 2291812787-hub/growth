import SwiftUI
import WebKit

struct RootView: View {
    @EnvironmentObject private var model: WebModel
    @State private var showSearch = false
    @State private var searchText = ""
    @State private var didFirstLoad = false

    var body: some View {
        NavigationStack {
            ZStack(alignment: .top) {
                // 底色调成页面自己的背景色，避免滚动回弹时露出白色
                Color(red: 0.969, green: 0.965, blue: 0.953).ignoresSafeArea()

                WebContainer(model: model)

                if model.isLoading && model.progress < 1 {
                    ProgressView(value: model.progress)
                        .progressViewStyle(.linear)
                        .tint(Color(red: 0.15, green: 0.13, blue: 0.11))
                }

                if model.offline {
                    OfflineBanner(lastLoaded: model.lastLoadedAt) {
                        model.reload()
                    }
                    .transition(.move(edge: .top).combined(with: .opacity))
                }
            }
            .animation(.easeOut(duration: 0.22), value: model.offline)
            .navigationTitle(Site.displayName)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { toolbar }
            .safeAreaInset(edge: .bottom, spacing: 0) {
                if showSearch { searchBar }
            }
            .onAppear {
                guard !didFirstLoad else { return }
                didFirstLoad = true
                model.load()
            }
        }
    }

    // MARK: - 工具栏

    @ToolbarContentBuilder
    private var toolbar: some ToolbarContent {
        ToolbarItem(placement: .navigationBarLeading) {
            Button {
                withAnimation(.easeInOut(duration: 0.2)) {
                    showSearch.toggle()
                    if !showSearch {
                        searchText = ""
                        model.clearSearch()
                    }
                }
            } label: {
                Image(systemName: showSearch ? "xmark" : "magnifyingglass")
            }
        }

        ToolbarItem(placement: .navigationBarTrailing) {
            Menu {
                Button {
                    model.reload()
                } label: {
                    Label("刷新", systemImage: "arrow.clockwise")
                }

                if let d = model.lastLoadedAt {
                    Text("数据更新于 \(d.formatted(.dateTime.month().day()))")
                }

                Divider()

                // 原生分享：分享的是「当前网页」，不是 App 自己造的内容，
                // 所以页面以后加东西这里不用改
                ShareLink(item: Site.url) {
                    Label("分享这个页面", systemImage: "square.and.arrow.up")
                }

                if let url = model.webView.url, url != Site.url {
                    ShareLink(item: url) {
                        Label("分享当前页面", systemImage: "link")
                    }
                }
            } label: {
                Image(systemName: "ellipsis.circle")
            }
        }
    }

    private var searchBar: some View {
        HStack(spacing: 8) {
            Image(systemName: "magnifyingglass")
                .foregroundStyle(.secondary)
            TextField("搜姓名 / 学号 / 超时", text: $searchText)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .submitLabel(.search)
                .onChange(of: searchText) { v in
                    model.search(v) { _ in }
                }
            if !searchText.isEmpty {
                Button {
                    searchText = ""
                    model.clearSearch()
                } label: {
                    Image(systemName: "xmark.circle.fill")
                        .foregroundStyle(.secondary)
                }
            }
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 11)
        .background(.regularMaterial)
        .overlay(alignment: .top) {
            Divider()
        }
    }
}

/// WKWebView 的 SwiftUI 外壳。
/// 注意：这里返回的是**单例 webview**，不是每次重建一个新的。
/// SwiftUI 会反复 diff 这个 view，如果每次 makeUIView 都新建，
/// 页面状态会不断丢失。
private struct WebContainer: UIViewRepresentable {
    let model: WebModel

    func makeUIView(context: Context) -> WKWebView {
        let wv = model.webView
        let gesture = UIPanGestureRecognizer(
            target: context.coordinator,
            action: #selector(Coordinator.handlePan(_:))
        )
        gesture.delegate = context.coordinator
        wv.scrollView.addGestureRecognizer(gesture)
        return wv
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}

    func makeCoordinator() -> Coordinator { Coordinator(model: model) }

    final class Coordinator: NSObject, UIGestureRecognizerDelegate {
        let model: WebModel
        init(model: WebModel) { self.model = model }

        /// 和 scrollView 自己的滚动手势并行识别，
        /// 只用来观察「已经拉到顶又继续下拉」这个动作
        func gestureRecognizer(_ g: UIGestureRecognizer,
                              shouldRecognizeSimultaneouslyWith other: UIGestureRecognizer) -> Bool {
            true
        }

        @objc func handlePan(_ g: UIPanGestureRecognizer) {
            guard g.state == .ended else { return }
            let sv = model.webView.scrollView
            let overscroll = sv.contentOffset.y + sv.adjustedContentInset.top
            let velocity = g.velocity(in: sv)
            // 下拉超过 ~70pt 且手指是往下甩的
            if overscroll < -70 && velocity.y > 300 {
                model.refreshIfAtTop()
            }
        }
    }
}

struct OfflineBanner: View {
    let lastLoaded: Date?
    let retry: () -> Void

    var body: some View {
        HStack(spacing: 10) {
            Image(systemName: "wifi.exclamationmark")
                .foregroundStyle(.orange)
            VStack(alignment: .leading, spacing: 1) {
                Text("连不上服务器")
                    .font(.subheadline.weight(.semibold))
                if let d = lastLoaded {
                    Text("显示的是 \(d.formatted(.dateTime.month().day())) 的数据")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                } else {
                    Text("下拉或点这里重试")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            }
            Spacer()
            Button("重试", action: retry)
                .font(.subheadline.weight(.semibold))
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 10)
        .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
        .overlay(
            RoundedRectangle(cornerRadius: 14, style: .continuous)
                .stroke(.orange.opacity(0.35), lineWidth: 1)
        )
        .padding(.horizontal, 12)
        .padding(.top, 6)
    }
}