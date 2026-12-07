// EdgeTouch: makes the Corsair XENEON EDGE touch panel work on macOS when the Edge is
// an extended display.
//
// macOS has no touchscreen support. The panel's USB touch controller also says it is an
// absolute mouse, so macOS puts touches on the wrong screen. EdgeTouch takes the touch
// controller for itself (so macOS gets nothing from it) and maps every touch onto the
// Edge display:
//
//   EdgeTouch                 touch -> mouse click/drag on the Edge display, then the
//                             cursor jumps back to where it was
//   EdgeTouch --show FILE     also shows FILE (or a URL) fullscreen on the Edge; touches
//                             go straight into the page (window.edgeTouch), the mouse
//                             cursor never moves
//
// Permissions (System Settings > Privacy & Security): "Input Monitoring" for the app that
// runs it (Terminal, or EdgeTouch itself), and "Accessibility" when not using --show.
import Cocoa
import IOKit.hid
import WebKit

struct Options {
    var vid = 0x27C0, pid = 0x0859        // "TouchScreen" (wch.cn) in the XENEON EDGE
    var screenName = "XENEON"
    var show: String? = nil
    var debug = false
    var raw = false
    var seize = true
    var keepCursor = false
    var digitizer = false                 // read the digitizer interface instead of the mouse one
    var swapXY = false, invertX = false, invertY = false
}

func usage() -> Never {
    print("""
    usage: EdgeTouch [--show FILE|URL] [options]
      --show FILE|URL   show a page fullscreen on the Edge and send touches into it
      --screen NAME     part of the display name (default XENEON)
      --keep-cursor     leave the cursor where you touched (default: move it back)
      --no-seize        do not take the touch controller exclusively (for testing)
      --digitizer       use the digitizer interface instead of the mouse interface
      --swap-xy --invert-x --invert-y   fix rotated or mirrored touch
      --vid HEX --pid HEX  other touch controller (default 27C0 / 0859)
      --debug           print each touch (down / move / up) and system messages
      --debug-raw       as --debug, plus every raw value from the touch controller
    """)
    exit(2)
}

var opts = Options()
do {
    var args = Array(CommandLine.arguments.dropFirst())
    func next() -> String { if args.isEmpty { usage() }; return args.removeFirst() }
    while !args.isEmpty {
        switch args.removeFirst() {
        case "--show": opts.show = next()
        case "--screen": opts.screenName = next()
        case "--keep-cursor": opts.keepCursor = true
        case "--no-seize": opts.seize = false
        case "--digitizer": opts.digitizer = true
        case "--swap-xy": opts.swapXY = true
        case "--invert-x": opts.invertX = true
        case "--invert-y": opts.invertY = true
        case "--vid": opts.vid = Int(next(), radix: 16) ?? opts.vid
        case "--pid": opts.pid = Int(next(), radix: 16) ?? opts.pid
        case "--debug": opts.debug = true
        case "--debug-raw": opts.debug = true; opts.raw = true
        default: usage()
        }
    }
}

// Without --debug, hide the system frameworks' own chatter (WebKit, AppKit and
// HID messages written to stderr). Our messages go to stdout and are kept.
if !opts.debug, let null = fopen("/dev/null", "w") { dup2(fileno(null), STDERR_FILENO) }
setenv("OS_ACTIVITY_MODE", "disable", 0)

func log(_ s: String) {
    let f = DateFormatter(); f.dateFormat = "HH:mm:ss"
    print("[\(f.string(from: Date()))] \(s)"); fflush(stdout)
}

// ------------------------------------------------------------------ the Edge display
func edgeScreen() -> NSScreen? {
    let all = NSScreen.screens
    if let s = all.first(where: { $0.localizedName.uppercased().contains(opts.screenName.uppercased()) }) { return s }
    return all.count > 1 ? all.last : nil
}

func displayID(_ s: NSScreen) -> CGDirectDisplayID? {
    (s.deviceDescription[NSDeviceDescriptionKey("NSScreenNumber")] as? NSNumber).map { CGDirectDisplayID($0.uint32Value) }
}

// ------------------------------------------------------------------ touch state
var tx = 0.0, ty = 0.0, tDown = false, wasDown = false, scheduled = false
var savedCursor: CGPoint? = nil
var lastPoint = CGPoint(x: -1, y: -1)
var window: NSPanel? = nil
var webView: WKWebView? = nil
let eventSource = CGEventSource(stateID: .hidSystemState)

func normalized(_ el: IOHIDElement, _ v: Int) -> Double {
    let lo = IOHIDElementGetLogicalMin(el), hi = IOHIDElementGetLogicalMax(el)
    guard hi > lo else { return 0 }
    return min(1, max(0, Double(v - lo) / Double(hi - lo)))
}

func postMouse(_ type: CGEventType, _ p: CGPoint) {
    guard let e = CGEvent(mouseEventSource: eventSource, mouseType: type, mouseCursorPosition: p, mouseButton: .left) else { return }
    e.setIntegerValueField(.mouseEventClickState, value: 1)
    e.post(tap: .cghidEventTap)
}

func flush() {
    var nx = tx, ny = ty
    if opts.swapXY { swap(&nx, &ny) }
    if opts.invertX { nx = 1 - nx }
    if opts.invertY { ny = 1 - ny }
    let phase: String? = tDown ? (wasDown ? "move" : "down") : (wasDown ? "up" : nil)
    wasDown = tDown
    guard let phase = phase else { return }

    if let wv = webView {
        // Page on the Edge: hand the touch straight to the page, in CSS pixels.
        let p = CGPoint(x: (nx * wv.bounds.width).rounded(), y: (ny * wv.bounds.height).rounded())
        if phase == "move" && p == lastPoint { return }
        lastPoint = p
        wv.evaluateJavaScript("window.edgeTouch && window.edgeTouch('\(phase)', \(p.x), \(p.y))", completionHandler: nil)
        if opts.debug && (phase != "move" || opts.raw) { log("page \(phase) \(p)") }
        return
    }

    guard let scr = edgeScreen(), let id = displayID(scr) else { log("no Edge display found"); return }
    let b = CGDisplayBounds(id)
    let p = CGPoint(x: b.minX + nx * (b.width - 1), y: b.minY + ny * (b.height - 1))
    switch phase {
    case "down":
        if !opts.keepCursor { savedCursor = CGEvent(source: nil)?.location }
        postMouse(.mouseMoved, p)
        postMouse(.leftMouseDown, p)
    case "move":
        if abs(p.x - lastPoint.x) < 1 && abs(p.y - lastPoint.y) < 1 { return }
        postMouse(.leftMouseDragged, p)
    default:
        postMouse(.leftMouseUp, p)
        if let s = savedCursor {
            savedCursor = nil
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.08) {
                if !tDown { CGWarpMouseCursorPosition(s); CGAssociateMouseAndMouseCursorPosition(1) }
            }
        }
    }
    lastPoint = p
    if opts.debug && (phase != "move" || opts.raw) { log("mouse \(phase) \(p)") }
}

// All values of one HID report arrive in one go; handle them together afterwards.
func schedule() {
    if scheduled { return }
    scheduled = true
    DispatchQueue.main.async { scheduled = false; flush() }
}

func intProp(_ d: IOHIDDevice, _ key: String) -> Int {
    (IOHIDDeviceGetProperty(d, key as CFString) as? NSNumber)?.intValue ?? 0
}

let valueCallback: IOHIDValueCallback = { _, _, _, value in
    let el = IOHIDValueGetElement(value)
    let page = Int(IOHIDElementGetUsagePage(el)), use = Int(IOHIDElementGetUsage(el))
    let v = IOHIDValueGetIntegerValue(value)
    let dev = IOHIDElementGetDevice(el)
    let devPage = intProp(dev, kIOHIDPrimaryUsagePageKey)
    if opts.raw {
        log(String(format: "dev %02X:%02X  page %02X usage %02X  value %d", devPage, intProp(dev, kIOHIDPrimaryUsageKey), page, use, v))
    }
    // The controller reports each touch on two interfaces; use only one of them.
    guard devPage == (opts.digitizer ? 0x0D : 0x01) else { return }
    switch (page, use) {
    case (0x01, 0x30): tx = normalized(el, v)
    case (0x01, 0x31): ty = normalized(el, v)
    case (0x09, 0x01), (0x0D, 0x42): tDown = v != 0
    default: return
    }
    schedule()
}

// ------------------------------------------------------------------ page window
func placeWindow() {
    guard let w = window, let scr = edgeScreen() else { return }
    w.setFrame(scr.frame, display: true)
}

func showPage(_ target: String) {
    guard let scr = edgeScreen() else { log("no Edge display found, cannot show the page"); return }
    let w = NSPanel(contentRect: scr.frame, styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
    w.level = .statusBar
    w.collectionBehavior = [.canJoinAllSpaces, .stationary, .ignoresCycle, .fullScreenAuxiliary]
    w.backgroundColor = .black
    w.hidesOnDeactivate = false
    let wv = WKWebView(frame: NSRect(origin: .zero, size: scr.frame.size))
    wv.autoresizingMask = [.width, .height]
    w.contentView = wv
    if target.hasPrefix("http://") || target.hasPrefix("https://"), let u = URL(string: target) {
        wv.load(URLRequest(url: u))
    } else {
        let u = URL(fileURLWithPath: (target as NSString).expandingTildeInPath)
        wv.loadFileURL(u, allowingReadAccessTo: u.deletingLastPathComponent())
    }
    w.setFrame(scr.frame, display: true)
    w.orderFrontRegardless()
    window = w; webView = wv
    log("showing \(target) on \(scr.localizedName) \(Int(scr.frame.width))x\(Int(scr.frame.height))")
}

// ------------------------------------------------------------------ start
let app = NSApplication.shared
app.setActivationPolicy(.accessory)

if let s = edgeScreen() {
    log("Edge display: \(s.localizedName) \(Int(s.frame.width))x\(Int(s.frame.height))")
} else {
    log("no Edge display found yet (looking for \"\(opts.screenName)\")")
}

if let target = opts.show {
    showPage(target)
} else if !AXIsProcessTrustedWithOptions([kAXTrustedCheckOptionPrompt.takeUnretainedValue() as String: true] as CFDictionary) {
    log("needs Accessibility to click for you: System Settings > Privacy & Security > Accessibility")
}

NotificationCenter.default.addObserver(forName: NSApplication.didChangeScreenParametersNotification, object: nil, queue: .main) { _ in
    placeWindow()
}

if IOHIDCheckAccess(kIOHIDRequestTypeListenEvent) != kIOHIDAccessTypeGranted {
    IOHIDRequestAccess(kIOHIDRequestTypeListenEvent)
    log("needs Input Monitoring: System Settings > Privacy & Security > Input Monitoring")
}

let manager = IOHIDManagerCreate(kCFAllocatorDefault, IOOptionBits(kIOHIDOptionsTypeNone))
IOHIDManagerSetDeviceMatching(manager, [kIOHIDVendorIDKey: opts.vid, kIOHIDProductIDKey: opts.pid] as CFDictionary)
IOHIDManagerRegisterInputValueCallback(manager, valueCallback, nil)
IOHIDManagerRegisterDeviceMatchingCallback(manager, { _, _, _, d in
    log(String(format: "touch controller connected (interface %02X:%02X)", intProp(d, kIOHIDPrimaryUsagePageKey), intProp(d, kIOHIDPrimaryUsageKey)))
}, nil)
IOHIDManagerRegisterDeviceRemovalCallback(manager, { _, _, _, _ in log("touch controller disconnected") }, nil)
IOHIDManagerScheduleWithRunLoop(manager, CFRunLoopGetMain(), CFRunLoopMode.defaultMode.rawValue)

var r = IOHIDManagerOpen(manager, IOOptionBits(opts.seize ? kIOHIDOptionsTypeSeizeDevice : kIOHIDOptionsTypeNone))
if r != kIOReturnSuccess && opts.seize {
    log(String(format: "could not take the touch controller exclusively (0x%08X); macOS will also move the cursor", r))
    r = IOHIDManagerOpen(manager, IOOptionBits(kIOHIDOptionsTypeNone))
}
if r != kIOReturnSuccess {
    log(String(format: "could not open the touch controller (0x%08X). Check Input Monitoring.", r))
}

signal(SIGINT) { _ in exit(0) }
app.run()
