//! The backend benchmark of the original: what its desktop backend does for a window, without one.
//! The same steps as `bench/backend.blood`; see `bench/backend.py`.
//!   backend_bench watch CONTEXT     connect, discover, watch the pods until `zz-last` is told
//!   backend_bench idle N            connect c1..cN, discover each, and hold them
use nauvi::liveness::Prober;
use nauvi::resources;
use nauvi::watch::{self, Output};
use serde::Serialize;
use std::time::{Duration, Instant};

/// The message of `desktop/src/commands/watch.rs`; Tauri's channel serialises it for the webview.
#[derive(Serialize)]
#[serde(tag = "type", rename_all = "camelCase")]
enum WatchMessage {
    Batch { snapshot: bool, applied: Vec<resources::ResourceRow>, deleted: Vec<String> },
}

fn mark(name: &str, start: Instant) {
    println!("{name} {}", start.elapsed().as_nanos());
}

async fn session(context: &str) -> (kube::Client, Vec<resources::ResourceKind>) {
    let client = nauvi::client_for_context(Some(context)).await.unwrap();
    nauvi::server_version(&client, Duration::from_secs(5)).await.unwrap();
    let kinds = resources::discover(&client).await.unwrap();
    (client, kinds)
}

#[tokio::main]
async fn main() {
    let a: Vec<String> = std::env::args().collect();
    let start = Instant::now();
    if a[1] == "idle" {
        let mut held = vec![];
        for i in 1..=a[2].parse::<usize>().unwrap() {
            held.push(session(&format!("c{i}")).await);
        }
        mark("held", start);
        tokio::time::sleep(Duration::from_secs(3)).await;
        println!("{}", held.iter().map(|h| h.1.len()).sum::<usize>());
        return;
    }
    let (client, kinds) = session(&a[2]).await;
    mark("discovered", start);
    let kind = kinds.iter().find(|k| k.resource.kind == "Pod" && k.resource.group.is_empty()).unwrap();
    let prober = Prober::new(client.clone());
    let updates = watch::watch_resource(&client, &prober, kind, None);
    let (tell, mut told) = tokio::sync::mpsc::unbounded_channel();
    let watching = tokio::spawn(watch::run_batched(updates, watch::DEFAULT_FLUSH, move |out| {
        if let Output::Batch(b) = out {
            let (snapshot, rows) = (b.snapshot, b.applied.len());
            let last = !snapshot && b.applied.iter().any(|r| r.name == "zz-last");
            let text = serde_json::to_string(&WatchMessage::Batch { snapshot, applied: b.applied, deleted: b.deleted }).unwrap();
            let _ = tell.send((snapshot, rows, last, text.len()));
        }
    }));
    let mut batches = 0;
    while let Some((snapshot, rows, last, _)) = told.recv().await {
        if snapshot {
            mark(&format!("rows{rows}"), start);
        } else {
            batches += 1;
        }
        if last {
            mark("last", start);
            println!("batches {batches}");
            tokio::time::sleep(Duration::from_secs(3)).await;
            watching.abort();
            return;
        }
    }
}
