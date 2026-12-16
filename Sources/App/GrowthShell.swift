import SwiftUI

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