# What is ported

Written by `scripts/parity_table.py`, which fails when something of the original is missing here. The reference is nauvi v0.5.0.

## Core library, command line and MCP server

| Module of `src/` | Here | Remark |
|---|---|---|
| `access.rs` | `res/access.blood` |  |
| `action_access.rs` | `res/action_access.blood` |  |
| `actions.rs` | `res/actions.blood`, `res/action_types.blood`, `res/drain.blood` |  |
| `age.rs` | `base/age.blood` |  |
| `applications.rs` | `insight/applications.blood` |  |
| `args.rs` | `cli/spec.blood`, `cli/parse.blood`, `cli/help.blood`, `cli/usage.blood` |  |
| `ask_ai.rs` | `contexts/ask_ai.blood` |  |
| `ask_ai_skill.rs` | `contexts/ask_ai_skill.blood` |  |
| `attach.rs` | `shell/attach.blood` |  |
| `auth.rs` | `kube/auth.blood`, `kube/oidc.blood` |  |
| `bounded_list.rs` | `res/api.blood`, `mcpd/limits.blood` |  |
| `catalog/check.rs` | `contexts/catalog_check.blood` |  |
| `catalog/files.rs` | `contexts/catalog_files.blood` |  |
| `catalog/flat.rs` | `contexts/catalog.blood` |  |
| `catalog/local_files.rs` | `contexts/catalog_login.blood` |  |
| `catalog/mod.rs` | `contexts/catalog.blood` |  |
| `catalog/plugin_login.rs` | `contexts/catalog_login.blood` |  |
| `cli.rs` | `cli/main.blood`, `cli/print.blood` |  |
| `cli_docs.rs` | `cli/docs.blood` |  |
| `cli_links.rs` | `cli/links.blood` |  |
| `client.rs` | `kube/client.blood`, `kube/connect.blood`, `kube/conn.blood`, `kube/http.blood` |  |
| `connect_timeout.rs` | `kube/conn.blood`, `kube/connect.blood` |  |
| `context_mode.rs` | `shell/context_mode.blood` |  |
| `debug.rs` | `shell/debug.blood` |  |
| `describe.rs` | `res/describe.blood` |  |
| `errors.rs` | `kube/errors.blood`, `kube/json_text.blood` |  |
| `exec.rs` | `shell/exec.blood`, `kube/websocket.blood` |  |
| `exec_credentials.rs` | `kube/exec_credentials.blood` |  |
| `forward_client.rs` | `shell/forward_tunnel.blood` |  |
| `get.rs` | `res/get.blood` |  |
| `heap.rs` | - | gives glibc's freed pages back; Blood's allocator does not keep them on macOS |
| `helm/addons.rs` | `helm/addons.blood` |  |
| `helm/command.rs` | `helm/command.blood` |  |
| `helm/decode.rs` | `helm/decode.blood` |  |
| `helm/deploy.rs` | `helm/deploy.blood` |  |
| `helm/manifest.rs` | `helm/manifest.blood`, `helm/yaml_tree.blood` |  |
| `helm/mod.rs` | `helm/releases.blood`, `helm/types.blood` |  |
| `helm/print.rs` | `helm/print.blood` |  |
| `helm/repo.rs` | `helm/repo.blood` |  |
| `human.rs` | `base/quantity.blood`, `base/text.blood` |  |
| `image_security/cache.rs` | `images/cache.blood` |  |
| `image_security/config_audit.rs` | `images/config_audit.blood` |  |
| `image_security/go_buildinfo.rs` | `images/go_buildinfo.blood` |  |
| `image_security/grype_json.rs` | `images/scanner_json.blood` |  |
| `image_security/ignore.rs` | `images/ignore.blood` |  |
| `image_security/images.rs` | `images/pods.blood` |  |
| `image_security/kev.rs` | `images/kev.blood` |  |
| `image_security/kubescape.rs` | `images/kubescape.blood` |  |
| `image_security/local.rs` | `images/local.blood`, `images/run_capped.blood` |  |
| `image_security/mod.rs` | `images/types.blood`, `images/cluster.blood` |  |
| `image_security/paged.rs` | `images/listing.blood` |  |
| `image_security/render.rs` | `images/render.blood` |  |
| `image_security/report.rs` | `images/report.blood` |  |
| `image_security/running.rs` | `images/running.blood` |  |
| `image_security/store_path.rs` | `images/store_path.blood` |  |
| `image_security/triage.rs` | `images/triage.blood` |  |
| `image_security/trivy_json.rs` | `images/scanner_json.blood` |  |
| `image_security/trivy_operator.rs` | `images/trivy_operator.blood` |  |
| `kubeconfig_edit/emit.rs` | `contexts/edit_text.blood` |  |
| `kubeconfig_edit/mod.rs` | `contexts/edit.blood` |  |
| `kubeconfig_edit/text.rs` | `contexts/edit_text.blood` |  |
| `kubeconfig_edit/write.rs` | `contexts/edit_write.blood` |  |
| `kubectl_download.rs` | `contexts/kubectl_download.blood` |  |
| `lib.rs` | `workspace.blood` |  |
| `links.rs` | `contexts/links.blood` |  |
| `liveness.rs` | `kube/liveness.blood` |  |
| `logs.rs` | `logs/logs.blood`, `logs/follow.blood`, `logs/print.blood` |  |
| `main.rs` | `cli/main.blood` |  |
| `mcp/limits.rs` | `mcpd/limits.blood` |  |
| `mcp/list_table.rs` | `mcpd/list_table.blood` |  |
| `mcp/mod.rs` | `mcpd/args.blood` |  |
| `mcp/read_tools.rs` | `mcpd/read_tools.blood` |  |
| `mcp/redact.rs` | `mcpd/redact.blood` |  |
| `mcp/server.rs` | `mcpd/server.blood`, `mcpd/protocol.blood` |  |
| `mcp/tools.rs` | `mcpd/tools.blood` |  |
| `mcp/vulns_tool.rs` | `mcpd/vulns_tool.blood` |  |
| `mcp/write_tools.rs` | `mcpd/write_tools.blood` |  |
| `metrics.rs` | `insight/metrics.blood` |  |
| `node_shell.rs` | `shell/node_shell.blood` |  |
| `overview/applications_live.rs` | `insight/applications.blood`, `insight/live.blood` |  |
| `overview/live.rs` | `insight/live.blood` |  |
| `overview/mod.rs` | `insight/overview.blood` |  |
| `overview/summary.rs` | `insight/overview.blood` |  |
| `overview/workloads.rs` | `insight/workloads.blood` |  |
| `overview/workloads_live.rs` | `insight/workloads.blood`, `insight/live.blood` |  |
| `owner.rs` | `res/owner.blood` |  |
| `pods.rs` | `res/pods.blood` |  |
| `poll.rs` | `kube/poll.blood` |  |
| `portforward/cache.rs` | `shell/forward_cache.blood` |  |
| `portforward/mod.rs` | `shell/forward.blood`, `shell/forward_cli.blood` |  |
| `portforward/mux.rs` | `shell/forward_mux.blood` |  |
| `portforward/resolve.rs` | `shell/forward_resolve.blood` |  |
| `portforward/session.rs` | `shell/forward_session.blood` |  |
| `portforward/spdy.rs` | `shell/forward_spdy.blood` |  |
| `portforward/spec.rs` | `shell/forward_target.blood` |  |
| `portforward/tunnel.rs` | `shell/forward_tunnel.blood` |  |
| `portforward/warm.rs` | `shell/forward_warm.blood` |  |
| `problems.rs` | `insight/problems.blood` |  |
| `prometheus.rs` | `insight/prometheus.blood` |  |
| `prometheus_cluster.rs` | `insight/prometheus.blood` |  |
| `prometheus_disk.rs` | `insight/disk.blood` |  |
| `proxy.rs` | `kube/proxy.blood`, `kube/no_proxy.blood` |  |
| `proxy_tls.rs` | `kube/proxy_tls.blood` |  |
| `reconnect.rs` | `kube/reconnect.blood` |  |
| `registry_tags/auth.rs` | `tags/auth.blood`, `tags/programs.blood` |  |
| `registry_tags/bulk.rs` | `tags/bulk.blood` |  |
| `registry_tags/http.rs` | `tags/https.blood`, `tags/uri.blood` |  |
| `registry_tags/hub.rs` | `tags/hub.blood` |  |
| `registry_tags/images.rs` | `tags/workload_images.blood` |  |
| `registry_tags/mod.rs` | `tags/tags.blood` |  |
| `registry_tags/reference.rs` | `tags/reference.blood` |  |
| `registry_tags/text.rs` | `tags/text.blood` |  |
| `registry_tags/versions.rs` | `tags/versions.blood` |  |
| `registry_tags/workload.rs` | `tags/workload.blood` |  |
| `resources/apply.rs` | `res/apply.blood`, `res/apply_types.blood` |  |
| `resources/columns.rs` | `res/columns.blood` |  |
| `resources/columns_cost.rs` | - | a test of what the columns cost; bench/ measures the same work |
| `resources/custom_columns.rs` | `res/custom_columns.blood` |  |
| `resources/data.rs` | `res/data.blood` |  |
| `resources/detail.rs` | `res/detail.blood` |  |
| `resources/detail_watch.rs` | `res/detail_watch.blood` |  |
| `resources/discovery.rs` | `res/discovery.blood` |  |
| `resources/dra.rs` | `res/columns.blood` |  |
| `resources/image_column.rs` | `res/image_column.blood` |  |
| `resources/jsonpath.rs` | `res/jsonpath.blood` |  |
| `resources/manifests.rs` | `res/manifests.blood` |  |
| `resources/mask.rs` | `res/mask.blood` |  |
| `resources/mask_json.rs` | `res/mask.blood` |  |
| `resources/mod.rs` | `res/types.blood` |  |
| `resources/ops.rs` | `res/ops.blood`, `res/yaml_out.blood` |  |
| `resources/pod_containers.rs` | `res/pod_containers.blood` |  |
| `resources/pod_detail.rs` | `res/pod_detail.blood` |  |
| `resources/pod_env.rs` | `res/pod_env.blood` |  |
| `resources/pod_printer.rs` | `res/pod_printer.blood` |  |
| `resources/problems.rs` | `res/problems.blood` |  |
| `resources/rbac.rs` | `res/rbac.blood`, `res/rbac_cells.blood` |  |
| `resources/rebase.rs` | `res/rebase.blood` |  |
| `resources/related.rs` | `res/related.blood` |  |
| `resources/related_crd.rs` | `res/related_crd.blood` |  |
| `resources/related_local.rs` | `res/related_local.blood` |  |
| `resources/related_summary.rs` | `res/related_summary.blood` |  |
| `resources/secret_copy.rs` | `res/secret_copy.blood` |  |
| `resources/status.rs` | `res/status.blood` |  |
| `resources/table.rs` | `res/table.blood` |  |
| `resources/volume_source.rs` | `res/pod_detail.blood` |  |
| `resources/workload_status.rs` | `res/status.blood` |  |
| `shell_kubeconfig.rs` | `shell/shell_kubeconfig.blood` |  |
| `show_request.rs` | `contexts/show_request.blood` |  |
| `terminal.rs` | `shell/terminal.blood` |  |
| `text.rs` | `base/text.blood`, `res/txt.blood` |  |
| `usage_history.rs` | `insight/usage.blood` |  |
| `usage_reference.rs` | `insight/usage.blood` |  |
| `watch.rs` | `res/watch.blood`, `res/watcher.blood` |  |
| `workload_logs.rs` | `logs/workload.blood` |  |
| `workload_usage.rs` | `insight/workload_usage.blood` |  |

## Known differences

What still differs from the original on purpose or because Blood 0.0.25 cannot do it. Bugs of the original that are fixed here are in `BUGS.md`.

- TLS 1.3 only: Blood has no TLS 1.2. A server or proxy that only speaks 1.2 is refused with an error that says so.
- YAML syntax errors in a kubeconfig have other words, at the same place.
- U+2028 and a tab inside `[..]` are accepted in a kubeconfig.
- Watch batches go out 150 ms after their first change.
- `delete` of many objects and the requests for Helm releases go one after the other.
- `Conn.open` tries the addresses of a name in order; it has no quick fall back from IPv6 to IPv4.
- An interactive session sees a new window size within 250 ms, and ending it drops output that had not arrived.
- 100 port-forwards to a server without multiplexing take 191 MB; the original takes at most 41 MB.
- MCP: a number too big for a float in an unknown field gets an answer; a first message that is not `initialize` is shown as it came on stderr.
