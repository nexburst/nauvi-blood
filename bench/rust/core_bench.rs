//! The core benchmark of the original: the same tasks as `bench/main.blood`.
//! `core_bench TASK FILE TIMES [OUT]` prints the nanoseconds of every run, one per line.
use kube::api::{DynamicObject, ObjectList};
use nauvi::problems::{object_finding, pod_verdict, render, Owners, PodVerdict};
use nauvi::resources::bench_kind;
use nauvi::OutputFormat;
use std::hint::black_box;
use std::time::Instant;

fn objects(src: &[u8]) -> Vec<DynamicObject> {
    serde_json::from_slice::<ObjectList<DynamicObject>>(src).unwrap().items
}

fn run(task: &str, src: &[u8]) -> String {
    let kind = bench_kind("", "Pod", "pods");
    match task {
        "parse" => objects(src).len().to_string(),
        "table" => nauvi::render_objects(&kind, objects(src), OutputFormat::Table, false, true).unwrap(),
        "wide" => nauvi::render_objects(&kind, objects(src), OutputFormat::Wide, false, true).unwrap(),
        "yaml" => nauvi::render_objects(&kind, objects(src), OutputFormat::Yaml, false, true).unwrap(),
        "json" => nauvi::render_objects(&kind, objects(src), OutputFormat::Json, false, true).unwrap(),
        "problems" => {
            let owners = Owners::default();
            let now = jiff::Timestamp::now().as_second();
            let (mut found, mut history) = (vec![], vec![]);
            for o in objects(src) {
                let v = serde_json::to_value(o).unwrap();
                match pod_verdict(&v, &owners, now) {
                    PodVerdict::Problem(f) => found.push(f),
                    PodVerdict::History(f) => history.push(f),
                    PodVerdict::Fine => found.extend(object_finding(&kind.resource, &v, now)),
                }
            }
            render(found, history, &[], 200)
        }
        "redact" => nauvi::helm::redact_manifest(std::str::from_utf8(src).unwrap()).0,
        "kubeconfig" => {
            let kc = kube::config::Kubeconfig::from_yaml(std::str::from_utf8(src).unwrap()).unwrap();
            let names: Vec<_> = kc.contexts.iter().map(|c| format!("{}={}", c.name, c.context.as_ref().unwrap().cluster)).collect();
            names.join("\n")
        }
        _ => panic!("no task {task}"),
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let src = std::fs::read(&a[2]).unwrap();
    for i in 0..a[3].parse::<u32>().unwrap() {
        let start = Instant::now();
        let out = run(black_box(&a[1]), black_box(&src));
        let took = start.elapsed().as_nanos();
        black_box(&out);
        println!("{took}");
        if let (0, Some(path)) = (i, a.get(4)) {
            std::fs::write(path, &out).unwrap();
        }
    }
}
