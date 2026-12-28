// film SCENE [SCENE-BEFORE]   the pictures of a scene (see tour.py) as 1920x1080 frames, 30 a second, raw BGRA on stdout.
// Each picture stays until the time the next one was taken. The pointer, the keys and the words are drawn here, not by the app.
// "title" and "end" are cards.
import AppKit

let W = 1920, H = 1080, fps = 30.0
let win = CGRect(x: 232, y: 134, width: 1456, height: 910)  // y from below
let teal = NSColor(red: 0.37, green: 0.84, blue: 0.76, alpha: 1)
let space = CGColorSpace(name: CGColorSpace.sRGB)!
func canvas() -> CGContext {
    CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4, space: space,
              bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
}
func words(_ s: String, _ size: CGFloat, _ weight: NSFont.Weight, _ color: NSColor, y: CGFloat) {
    let a = NSAttributedString(string: s, attributes: [.font: NSFont.systemFont(ofSize: size, weight: weight), .foregroundColor: color])
    a.draw(at: NSPoint(x: (CGFloat(W) - a.size().width) / 2, y: y))
}
func ground(_ c: CGContext) {
    let g = CGGradient(colorsSpace: space, colors: [CGColor(red: 0.055, green: 0.10, blue: 0.12, alpha: 1), CGColor(red: 0.02, green: 0.03, blue: 0.045, alpha: 1)] as CFArray, locations: [0, 1])!
    c.drawLinearGradient(g, start: CGPoint(x: 0, y: H), end: .zero, options: [])
}

struct Shot { var t = 0.0, x = 0.0, y = 0.0, down = false, key = "", says = "", file = "" }
func shots(_ dir: String) -> [Shot] {
    let rows = try! String(contentsOfFile: dir + "/frames.tsv", encoding: .utf8).split(separator: "\n")
    return rows.enumerated().map { i, r in
        let f = r.split(separator: "\t", omittingEmptySubsequences: false).map(String.init)
        let file = dir + String(format: "/f/%05d.png", i)
        let at = try! FileManager.default.attributesOfItem(atPath: file)[.modificationDate] as! Date
        return Shot(t: at.timeIntervalSinceReferenceDate, x: Double(f[0])!, y: Double(f[1])!, down: f[2] == "1", key: f[3], says: f[4], file: file)
    }
}

/// The ground with a picture of the app on it.
func plate(_ file: String) -> CGImage {
    let c = canvas(); ground(c)
    let img = NSBitmapImageRep(data: try! Data(contentsOf: URL(fileURLWithPath: file)))!.cgImage!
    let shape = CGPath(roundedRect: win, cornerWidth: 14, cornerHeight: 14, transform: nil)
    c.saveGState(); c.setShadow(offset: CGSize(width: 0, height: -10), blur: 40, color: CGColor(gray: 0, alpha: 0.7))
    c.addPath(shape); c.setFillColor(.black); c.fillPath(); c.restoreGState()
    c.saveGState(); c.addPath(shape); c.clip(); c.interpolationQuality = .high; c.draw(img, in: win); c.restoreGState()
    c.addPath(shape); c.setStrokeColor(CGColor(gray: 1, alpha: 0.14)); c.setLineWidth(1.5); c.strokePath()
    return c.makeImage()!
}
let arrow: CGPath = {
    let p = CGMutablePath()  // points down from its tip
    p.addLines(between: [(0, 0), (0, -25), (5.6, -19.8), (9.4, -28.6), (13.4, -26.9), (9.7, -18.2), (17.4, -17.6)].map { CGPoint(x: $0.0, y: $0.1) })
    p.closeSubpath(); return p
}()
func over(_ c: CGContext, _ s: Shot, since: Double?) {
    let k = win.width / 1280, x = win.minX + s.x * k, y = win.maxY - s.y * k
    if let since, since < 0.4 {
        let r = 10 + 60 * since; c.setStrokeColor(teal.withAlphaComponent(1 - since / 0.4).cgColor); c.setLineWidth(4)
        c.strokeEllipse(in: CGRect(x: x - r, y: y - r, width: 2 * r, height: 2 * r))
    }
    c.saveGState(); c.translateBy(x: x, y: y); c.scaleBy(x: 1.25, y: 1.25)
    c.setShadow(offset: CGSize(width: 0, height: -2), blur: 5, color: CGColor(gray: 0, alpha: 0.6))
    c.addPath(arrow); c.setFillColor(.black); c.setStrokeColor(.white); c.setLineWidth(2.4); c.setLineJoin(.round); c.drawPath(using: .fillStroke)
    c.restoreGState()
    words(s.says, 36, .semibold, .white, y: 50)
    if !s.key.isEmpty {
        let a = NSAttributedString(string: s.key, attributes: [.font: NSFont.systemFont(ofSize: 34, weight: .bold), .foregroundColor: NSColor.black])
        let w = max(64, a.size().width + 36), box = CGRect(x: win.maxX - w, y: 42, width: w, height: 60)
        c.addPath(CGPath(roundedRect: box, cornerWidth: 12, cornerHeight: 12, transform: nil)); c.setFillColor(teal.cgColor); c.fillPath()
        a.draw(at: NSPoint(x: box.midX - a.size().width / 2, y: box.midY - a.size().height / 2))
    }
}
func card(_ name: String) -> CGImage {
    let c = canvas(); NSGraphicsContext.current = NSGraphicsContext(cgContext: c, flipped: false); ground(c)
    NSImage(contentsOfFile: "packaging/icon.png")!.draw(in: NSRect(x: 860, y: 640, width: 200, height: 200))
    words("nauvi, escrito en Blood", 84, .bold, .white, y: 480)
    words(name == "end" ? "Core, CLI y escritorio, en un solo lenguaje" : "Tour de la app de escritorio", 42, .medium, teal, y: 400)
    words("La app real, sobre un clúster de prueba. El puntero y los textos se dibujaron encima.", 26, .regular, NSColor(white: 1, alpha: 0.6), y: 110)
    return c.makeImage()!
}
func isCard(_ p: String) -> Bool { ["title", "end"].contains((p as NSString).lastPathComponent) }
func last(_ p: String) -> CGImage {
    if isCard(p) { return card((p as NSString).lastPathComponent) }
    let s = shots(p).last!, c = canvas(); NSGraphicsContext.current = NSGraphicsContext(cgContext: c, flipped: false)
    c.draw(plate(s.file), in: CGRect(x: 0, y: 0, width: W, height: H)); over(c, s, since: nil)
    return c.makeImage()!
}

let me = CommandLine.arguments[1], full = CGRect(x: 0, y: 0, width: W, height: H)
let before = CommandLine.arguments.count > 2 ? last(CommandLine.arguments[2]) : nil
let c = canvas(); let g = NSGraphicsContext(cgContext: c, flipped: false)
let all = isCard(me) ? [] : shots(me)
let still = isCard(me) ? card((me as NSString).lastPathComponent) : nil
let total = still != nil ? 3.0 : all.last!.t - all[0].t + 0.1
var at = -1, i = 0, pressed: Double?, image = still
for n in 0..<Int(total * fps) {
    autoreleasepool {
        let t = Double(n) / fps
        NSGraphicsContext.current = g
        if still == nil {
            let now = all[0].t + t
            while i + 1 < all.count && all[i + 1].t <= now { i += 1; if all[i].down && !all[i - 1].down { pressed = all[i].t } }
            if at != i { at = i; image = plate(all[i].file); NSGraphicsContext.current = g }
        }
        c.draw(image!, in: full)
        if still == nil {
            var s = all[i]
            if i + 1 < all.count {  // the pointer glides between two pictures
                let f = min(1, (all[0].t + t - s.t) / max(0.001, all[i + 1].t - s.t))
                s.x += (all[i + 1].x - s.x) * f; s.y += (all[i + 1].y - s.y) * f
            }
            over(c, s, since: pressed.map { all[0].t + t - $0 })
        }
        if let before, t < 0.4 { c.saveGState(); c.setAlpha(1 - t / 0.4); c.draw(before, in: full); c.restoreGState() }
        FileHandle.standardOutput.write(Data(bytes: c.data!, count: W * H * 4))
    }
}
