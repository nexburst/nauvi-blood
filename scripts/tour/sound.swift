// sound OUT.wav CARD-SECONDS SCENE…   the sound of the tour: music, and a sound for each click, key and scroll of the steps, at the
// time of the picture taken after it. All of it is made here; nothing is recorded or borrowed.
import Foundation

let rate = 44100.0, bpm = 96.0, beat = 60 / bpm, bar = 4 * beat
struct Track {
    var l: [Float], r: [Float]
    init(_ s: Double) { l = Array(repeating: 0, count: Int(s * rate)); r = l }
    mutating func add(_ at: Double, _ len: Double, pan: Double = 0, _ f: (Double) -> Double) {
        let i0 = Int(at * rate), a = Float(cos((pan + 1) * .pi / 4)), b = Float(sin((pan + 1) * .pi / 4))
        for n in 0..<Int(len * rate) where i0 + n >= 0 && i0 + n < l.count { let v = Float(f(Double(n) / rate)); l[i0 + n] += v * a; r[i0 + n] += v * b }
    }
    mutating func mix(_ t: Track, _ g: Float) { for i in l.indices { l[i] += t.l[i] * g; r[i] += t.r[i] * g } }
}
var seed: UInt64 = 42
func noise() -> Double { seed = seed &* 6364136223846793005 &+ 1442695040888963407; return Double(Int64(bitPattern: seed) >> 11) / Double(1 << 52) }
/// A two pole band pass, for noise with a pitch. Not above 5 kHz: it blows up there.
struct Band {
    var lo = 0.0, hi = 0.0; let f: Double, q: Double
    init(_ hz: Double, _ q: Double) { f = 2 * sin(.pi * hz / rate); self.q = q }
    mutating func run(_ x: Double) -> Double { lo += f * hi; let h = x - lo - q * hi; hi += f * h; return hi }
}
func hz(_ midi: Double) -> Double { 440 * pow(2, (midi - 69) / 12) }

// What happens when: (seconds, what).
var events: [(Double, String)] = [], cuts: [Double] = []
let args = CommandLine.arguments, cards = Double(args[2])!
var clock = cards
for dir in args[3...] {
    let steps = try! String(contentsOfFile: dir + "/steps", encoding: .utf8).split(separator: "\n")
    var waiting: [String] = [], k = 0, t0 = 0.0, last = 0.0
    for s in steps {
        if !s.hasPrefix("shot ") { if k > 0 { waiting.append(String(s)) }; continue }
        let at = (try! FileManager.default.attributesOfItem(atPath: String(s.dropFirst(5)))[.modificationDate] as! Date).timeIntervalSinceReferenceDate
        if k == 0 { t0 = at }
        for w in waiting { events.append((clock + at - t0, w)) }
        waiting = []; k += 1; last = at
    }
    cuts.append(clock)
    clock += Double(Int((last - t0 + 0.1) * 30)) / 30  // as film.swift counts
}
cuts.append(clock)
let total = clock + cards

// The sounds of the hand.
var fx = Track(total)
func tick(_ at: Double, _ pitch: Double, _ g: Double, pan: Double = 0) {  // a small switch: a click with some body
    var b = Band(pitch, 0.5)
    fx.add(at, 0.05, pan: pan) { t in (b.run(noise()) * exp(-t * 260) + sin(2 * .pi * 190 * t) * exp(-t * 130) * 0.5) * g }
}
func slide(_ at: Double, _ from: Double, _ to: Double, _ len: Double, _ g: Double) {
    var p = 0.0
    fx.add(at, len * 2) { t in p += (to + (from - to) * exp(-t / len * 3)) / rate; return sin(2 * .pi * p) * min(1, t * 300) * exp(-t / len * 3) * g }
}
func bell(_ at: Double, _ midi: Double, _ g: Double) {
    fx.add(at, 1.4) { t in (sin(2 * .pi * hz(midi) * t) + 0.3 * sin(2 * .pi * hz(midi) * 2 * t) * exp(-t * 5)) * min(1, t * 400) * exp(-t * 4) * g }
}
var wheel = 0.0
for (at, what) in events {
    let w = what.split(separator: " ").map(String.init)
    switch w[0] {
    case "click", "right", "double":
        for d in w[0] == "double" ? [0, 0.14] : [0.0] { tick(at + d, w[0] == "right" ? 2100 : 2900, 0.5); tick(at + d + 0.075, 3600, 0.25) }
        if w[0] == "right" { slide(at + 0.02, 380, 620, 0.09, 0.12) }
    case "text": tick(at + abs(noise()) * 0.02, 1500 + noise() * 350, 0.4, pan: noise() * 0.25)
    case "key":
        tick(at, w[1] == "enter" ? 900 : 1300, 0.5)
        if w[1] == "cmd+k" || w[1] == "cmd+," { slide(at + 0.02, 420, 880, 0.1, 0.16) }
        if w[1] == "escape" { slide(at + 0.02, 700, 360, 0.09, 0.13) }
        if w[1] == "enter" { slide(at + 0.02, 520, 660, 0.08, 0.12) }
    case "wheel": if at - wheel > 0.085 { wheel = at; tick(at, 4200, 0.17) }
    case "#": bell(at + 0.75, 78, 0.13); bell(at + 0.9, 81, 0.13); bell(at + 1.05, 86, 0.15)  // in the music's key
    default: break
    }
}
for c in cuts {  // a breath of air at each cut
    var lo = 0.0
    fx.add(c - 0.15, 0.6) { t in let up = sin(.pi * t / 0.6); lo += (0.04 + 0.16 * up) * (noise() - lo); return lo * up * up * 0.5 }
}

// The music, D major at 96: four chords of two bars, soft keys over a pad, bass and a quiet beat from the fifth bar on.
let chords: [(Double, [Double])] = [(38, [62, 66, 69, 73, 76]), (35, [59, 62, 66, 69, 73]), (31, [59, 62, 66, 67, 74]), (33, [57, 62, 64, 69, 71])]
let bars = Int((total / bar).rounded(.down)), ending = Double(bars - 2) * bar
var keys = Track(total), pad = Track(total), low = Track(total), drums = Track(total)
var kicks: [Double] = []
func note(_ at: Double, _ m: Double, _ g: Double, pan: Double, len: Double = 2.2) {
    let f = hz(m)
    keys.add(at, len, pan: pan) { t in  // an electric piano: a sine that a second one rings at the start
        sin(2 * .pi * f * t + 1.1 * exp(-t * 7) * sin(2 * .pi * f * 2 * t) + 0.25 * exp(-t * 16) * sin(2 * .pi * f * 7 * t)) * min(1, t * 250) * exp(-t * 1.9) * g
    }
}
let walks: [[Int]] = [[0, 2, 4, 3, 1, 2, 4, 2], [1, 3, 4, 2, 0, 3, 2, 4], [0, 2, 3, 4, 2, 1, 3, 2]]
for b in 0..<bars {
    let at = Double(b) * bar, over = at >= ending - 0.01, (root, notes) = over ? chords[0] : chords[(b / 2) % 4]
    if over && b != bars - 2 { continue }
    if b % 2 == 0 || over {
        let len = (over ? 2.4 : 2.0) * bar
        for (i, m) in notes.enumerated() { for d in [-0.06, 0.05] {
            var lp = 0.0, lp2 = 0.0, p = abs(noise()); let f = hz(m - 12 + d)
            pad.add(at, len + 0.6, pan: (Double(i) - 2) * 0.3 + d * 4) { t in
                p += f / rate; p -= p.rounded(.down)
                let cut = 0.045 + 0.02 * sin(2 * .pi * 0.11 * (at + t))
                lp += cut * (2 * p - 1 - lp); lp2 += cut * (lp - lp2)
                return lp2 * min(1, t / 0.9) * min(1, max(0, (len + 0.6 - t) / 0.9)) * 0.1
            }
        } }
    }
    if over { for (i, m) in ([50] + notes).enumerated() { note(at + Double(i) * 0.09, m, 0.2, pan: Double(i - 2) * 0.2, len: 5) }; continue }
    let calm = b < 4 || (b / 4) % 6 == 5  // the start, and four bars to breathe in the middle
    for (i, k) in walks[(b / 2) % 3].enumerated() where !(b % 4 == 3 && i > 5) && !(calm && i % 2 == 1) {
        note(at + Double(i) * beat / 2 + (i % 2 == 1 ? 0.028 : 0), notes[k] + (b % 8 >= 6 && i == 4 ? 12 : 0), (i % 4 == 0 ? 0.17 : 0.115), pan: Double(k - 2) * 0.28)
    }
    let f = hz(root)
    for (s, len) in calm ? [(0.0, 3.6)] : [(0.0, 1.4), (1.5, 0.45), (2.5, 1.2)] {
        low.add(at + s * beat, len * beat + 0.1) { t in
            (sin(2 * .pi * f * t) + 0.35 * sin(4 * .pi * f * t) + 0.12 * sin(6 * .pi * f * t)) * min(1, t * 120) * min(1, max(0, (len * beat + 0.1 - t) * 14)) * 0.24 }
    }
    if calm { continue }
    for s in b % 2 == 0 ? [0.0, 2.5] : [0.0, 1.75, 2.5] {
        kicks.append(at + s * beat); var p = 0.0
        drums.add(at + s * beat, 0.3) { t in p += (46 + 85 * exp(-t * 38)) / rate; return sin(2 * .pi * p) * exp(-t * 13) * 0.5 }
    }
    for s in [1.0, 3.0] { var n = Band(1900, 0.9); drums.add(at + s * beat, 0.2, pan: 0.1) { t in n.run(noise()) * exp(-t * 32) * 0.22 } }
    for i in 0..<8 { var was = 0.0; drums.add(at + Double(i) * beat / 2 + (i % 2 == 1 ? 0.028 : 0), 0.06, pan: -0.25) { t in let x = noise(), y = x - was; was = x; return y * exp(-t * 95) * (i % 2 == 1 ? 0.05 : 0.025) } }
}
for k in kicks {  // the pad makes room for the kick
    for n in 0..<Int(0.28 * rate) { let i = Int(k * rate) + n; if i < pad.l.count { let g = Float(0.45 + 0.55 * Double(n) / (0.28 * rate)); pad.l[i] *= g; pad.r[i] *= g } }
}
/// A room: eight combs and three all passes for each ear.
func room(_ x: [Float], _ off: Int) -> [Float] {
    var out = [Float](repeating: 0, count: x.count)
    for d in [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617] {
        var buf = [Float](repeating: 0, count: d + off), i = 0, lp: Float = 0
        for n in x.indices { let y = buf[i]; out[n] += y; lp = y * 0.75 + lp * 0.25; buf[i] = x[n] * 0.12 + lp * 0.86; i = (i + 1) % buf.count }
    }
    for d in [556, 441, 341] {
        var buf = [Float](repeating: 0, count: d + off), i = 0
        for n in out.indices { let y = buf[i], v = out[n] + y * 0.5; buf[i] = v; out[n] = y - v * 0.5; i = (i + 1) % buf.count }
    }
    return out
}
var wet = Track(total); wet.mix(keys, 1); wet.mix(pad, 0.5); wet.mix(fx, 0.12); wet.mix(drums, 0.08)
let late = Int(beat * 0.75 * rate)  // the keys echo from the other side
for n in late..<keys.l.count { let a = keys.l[n - late] * 0.3, b = keys.r[n - late] * 0.3; keys.l[n] += b; keys.r[n] += a }
wet.l = room(wet.l, 0); wet.r = room(wet.r, 23)
var out = Track(total)
for (t, g) in [(keys, 1.25), (pad, 0.7), (low, 0.65), (drums, 0.9), (wet, 0.7)] as [(Track, Float)] { out.mix(t, g) }
let n = out.l.count
for i in 0..<n {  // the music in and out, and the hand over it
    let t = Double(i) / rate, g = Float(min(1, t / 0.6) * min(1, (total - t) / 2.0)) * 0.55
    out.l[i] = tanh(out.l[i] * g + fx.l[i] * 0.55); out.r[i] = tanh(out.r[i] * g + fx.r[i] * 0.55)
}
var data = Data(); func put<T>(_ v: T) { withUnsafeBytes(of: v) { data.append(contentsOf: $0) } }
data.append(contentsOf: "RIFF".utf8); put(UInt32(36 + n * 4)); data.append(contentsOf: "WAVEfmt ".utf8)
put(UInt32(16)); put(UInt16(1)); put(UInt16(2)); put(UInt32(rate)); put(UInt32(rate * 4)); put(UInt16(4)); put(UInt16(16))
data.append(contentsOf: "data".utf8); put(UInt32(n * 4))
for i in 0..<n { put(Int16(max(-1, min(1, out.l[i])) * 32000)); put(Int16(max(-1, min(1, out.r[i])) * 32000)) }
try! data.write(to: URL(fileURLWithPath: args[1]))
print("\(events.count) sounds, \(cuts.count) cuts, \(String(format: "%.2f", total)) s; kinds: " + Dictionary(grouping: events, by: { String($0.1.split(separator: " ")[0]) }).map { "\($0.key) \($0.value.count)" }.sorted().joined(separator: ", "))
