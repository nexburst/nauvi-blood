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
| `heap.rs` | `res/watch.blood` | `std.mem.trim_heap`, at the same two points |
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

## Desktop commands

| Command of `desktop/src/commands/` | Here | Remark |
|---|---|---|
| `actions::cmd_bulk_delete` | `act/act.blood`, `res/actions.blood` |  |
| `actions::cmd_cancel_drain` | `act/act.blood`, `act/dialog.blood` |  |
| `actions::cmd_check_actions` | `sheet/verbs.blood`, `panel/actions.blood`, `res/action_access.blood` |  |
| `actions::cmd_drain_node` | `act/act.blood`, `res/drain.blood` |  |
| `actions::cmd_run_action` | `act/act.blood`, `res/actions.blood` |  |
| `applications::cmd_applications_start` | `home/apps.blood`, `home/home.blood`, `insight/applications.blood` |  |
| `applications::cmd_applications_stop` | `home/home.blood` | the feed ends with its stream |
| `ask_ai::cmd_ask_ai_setup` | `prefs/ask.blood`, `contexts/ask_ai.blood` |  |
| `ask_ai::cmd_ask_ai_skill_remove` | `prefs/ask.blood`, `contexts/ask_ai_skill.blood` |  |
| `ask_ai::cmd_ask_ai_start` | `prefs/ask.blood`, `dock/term_job.blood` |  |
| `autostart::cmd_autostart_enabled` | `prefs/autostart.blood` |  |
| `autostart::cmd_autostart_set` | `prefs/autostart.blood` |  |
| `catalog::cmd_add_kubeconfig_source` | `home/sources.blood`, `desk/sources.blood` |  |
| `catalog::cmd_answer_exec_command` | `rail/dialogs.blood`, `fleet/fleet.blood`, `desk/approvals.blood` |  |
| `catalog::cmd_check_context` | `fleet/fleet.blood`, `contexts/catalog_check.blood` |  |
| `catalog::cmd_exec_commands` | `fleet/fleet.blood`, `rail/nodes.blood`, `desk/approvals.blood` |  |
| `catalog::cmd_kubeconfig_sources` | `desk/sources.blood` |  |
| `catalog::cmd_paste_kubeconfig` | `home/sources.blood`, `desk/sources.blood` |  |
| `catalog::cmd_remove_kubeconfig_source` | `rail/nodes.blood`, `fleet/fleet.blood`, `desk/sources.blood` |  |
| `cluster::cmd_check_access` | `win/jobs.blood`, `res/access.blood` |  |
| `cluster::cmd_default_namespace` | `win/jobs.blood` |  |
| `cluster::cmd_discover` | `win/jobs.blood`, `res/discovery.blood` |  |
| `cluster::cmd_get_metrics` | `sheet/live.blood`, `insight/metrics.blood` |  |
| `cluster::cmd_list_contexts` | `win/jobs.blood` |  |
| `cluster::cmd_list_namespaces` | `win/jobs.blood` |  |
| `cluster::cmd_server_version` | `win/jobs.blood` |  |
| `cluster::cmd_set_context` | `win/window.blood`, `win/jobs.blood` |  |
| `clusters::cmd_cluster_connect` | `rail/nodes.blood`, `win/jobs.blood` |  |
| `clusters::cmd_cluster_disconnect` | `win/window.blood`, `desk/idle.blood` |  |
| `clusters::cmd_cluster_health` | `win/jobs.blood`, `kube/liveness.blood` |  |
| `clusters::cmd_cluster_reconnect` | `win/jobs.blood`, `kube/reconnect.blood` |  |
| `clusters::cmd_cluster_retry_now` | `win/jobs.blood`, `kube/reconnect.blood` |  |
| `debug::cmd_debug_start` | `act/debug.blood`, `dock/term_job.blood`, `shell/debug.blood` |  |
| `debug::cmd_node_shell_cleanup` | `act/act.blood`, `shell/node_shell.blood` |  |
| `debug::cmd_node_shell_leftovers` | `act/act.blood`, `shell/node_shell.blood` |  |
| `debug::cmd_node_shell_start` | `dock/term_job.blood`, `shell/node_shell.blood` |  |
| `exec::cmd_attach_start` | `dock/term_job.blood`, `shell/attach.blood` |  |
| `exec::cmd_exec_ack` | `dock/term_job.blood` | output goes to the screen in this process, so nothing has to say it arrived |
| `exec::cmd_exec_close` | `dock/term.blood` |  |
| `exec::cmd_exec_input` | `dock/term.blood`, `dock/term_job.blood` |  |
| `exec::cmd_exec_resize` | `dock/term.blood`, `dock/term_job.blood` |  |
| `exec::cmd_exec_start` | `dock/term_job.blood`, `shell/exec.blood` |  |
| `files::cmd_save_csv` | `sheet/csv.blood`, `sheet/live.blood` |  |
| `helm::cmd_helm_charts` | `packs/packs.blood`, `helm/releases.blood` |  |
| `helm::cmd_helm_get` | `packs/releases.blood`, `packs/packs.blood` |  |
| `helm::cmd_helm_list` | `packs/releases.blood`, `packs/packs.blood` |  |
| `helm::cmd_helm_rollback` | `packs/releases.blood`, `packs/packs.blood`, `helm/command.blood` |  |
| `helm::cmd_helm_uninstall` | `packs/releases.blood`, `packs/packs.blood`, `helm/command.blood` |  |
| `helm::cmd_helm_version` | `packs/packs.blood`, `helm/command.blood` |  |
| `helm_charts::cmd_helm_chart_show` | `packs/charts.blood`, `packs/packs.blood` |  |
| `helm_charts::cmd_helm_chart_versions` | `packs/charts.blood`, `packs/packs.blood` |  |
| `helm_charts::cmd_helm_install` | `packs/deploy.blood`, `packs/packs.blood` |  |
| `helm_charts::cmd_helm_repo_add` | `packs/charts.blood`, `packs/packs.blood` |  |
| `helm_charts::cmd_helm_repo_list` | `packs/charts.blood`, `packs/packs.blood` |  |
| `helm_charts::cmd_helm_repo_remove` | `packs/charts.blood`, `packs/packs.blood` |  |
| `helm_charts::cmd_helm_repo_update` | `packs/charts.blood`, `packs/packs.blood` |  |
| `helm_charts::cmd_helm_search` | `packs/charts.blood`, `packs/packs.blood` |  |
| `helm_charts::cmd_helm_upgrade` | `packs/deploy.blood`, `packs/packs.blood` |  |
| `help::cmd_diagnostics` | `prefs/about.blood` |  |
| `help::cmd_help_open` | `prefs/prefs.blood`, `win/jobs.blood` |  |
| `help::cmd_log_ui_error` | - | the interface is no other program whose errors have to be handed over |
| `image_config::cmd_image_config_detail` | `vulns/vulns.blood`, `images/kubescape.blood` |  |
| `image_config::cmd_image_config_summary` | `vulns/vulns.blood`, `images/kubescape.blood` |  |
| `image_scan::cmd_image_scan` | `vulns/vulns.blood`, `desk/scanner.blood` |  |
| `image_scan::cmd_image_scan_cancel` | `vulns/vulns.blood`, `desk/scanner.blood` |  |
| `image_scan::cmd_image_scanner_approve` | `prefs/security.blood`, `desk/scanner.blood` |  |
| `image_scan::cmd_image_scanner_forget` | `prefs/security.blood`, `desk/scanner.blood` |  |
| `image_scan::cmd_image_scanner_status` | `prefs/security.blood`, `desk/scanner.blood` |  |
| `image_security::cmd_image_security_image` | `vulns/vulns.blood`, `desk/images.blood` |  |
| `image_security::cmd_image_security_summary` | `vulns/vulns.blood`, `home/images.blood`, `sheet/live.blood`, `desk/images.blood` |  |
| `image_triage::cmd_image_kev_update` | `desk/images.blood`, `images/kev.blood`, `prefs/security.blood` |  |
| `image_triage::cmd_image_triage_status` | `vulns/triage.blood`, `images/triage.blood` |  |
| `kubeconfig_edit::cmd_plan_context_removal` | `rail/nodes.blood`, `rail/dialogs.blood`, `desk/edit.blood`, `contexts/edit.blood` |  |
| `kubeconfig_edit::cmd_remove_context_from_kubeconfig` | `rail/nodes.blood`, `desk/edit.blood`, `contexts/edit_write.blood` |  |
| `kubectl::cmd_kubectl_download` | `bits/kubectl_offer.blood`, `contexts/kubectl_download.blood` |  |
| `kubectl::cmd_kubectl_match` | `bits/kubectl_offer.blood`, `contexts/kubectl_download.blood` |  |
| `links::cmd_check_link` | `win/links.blood`, `contexts/links.blood` |  |
| `links::cmd_object_link` | `sheet/menus.blood`, `panel/panel.blood`, `contexts/links.blood` |  |
| `links::cmd_take_link` | `win/links.blood`, `desk/link.blood`, `desk/instance.blood` |  |
| `local_shell::cmd_local_shell_ack` | - | as `exec::cmd_exec_ack` |
| `local_shell::cmd_local_shell_close` | `dock/term.blood` |  |
| `local_shell::cmd_local_shell_input` | `dock/term.blood`, `dock/term_job.blood` |  |
| `local_shell::cmd_local_shell_resize` | `dock/term.blood`, `dock/term_job.blood` |  |
| `local_shell::cmd_local_shell_start` | `dock/term_job.blood`, `shell/terminal.blood`, `shell/shell_kubeconfig.blood` |  |
| `logs::cmd_log_ack` | - | lines go to the view in this process; it takes a bounded number of them per turn |
| `logs::cmd_save_logs` | `dock/log_job.blood` |  |
| `logs::cmd_stop_logs` | `dock/log.blood` |  |
| `logs::cmd_stream_pod_all_logs` | `dock/log_job.blood`, `logs/follow.blood` |  |
| `logs::cmd_stream_pod_logs` | `dock/log_job.blood`, `logs/follow.blood` |  |
| `logs::cmd_stream_workload_logs` | `dock/log_job.blood`, `logs/workload.blood` |  |
| `metrics_addons::cmd_metrics_addon_access` | `packs/packs.blood`, `helm/addons.blood` |  |
| `metrics_addons::cmd_metrics_addon_install` | `packs/packs.blood`, `packs/deploy.blood`, `helm/addons.blood` |  |
| `metrics_addons::cmd_metrics_addons` | `home/home.blood`, `helm/addons.blood` |  |
| `overview::cmd_overview_start` | `home/home.blood`, `home/overview.blood`, `insight/overview.blood` |  |
| `overview::cmd_overview_stop` | `home/home.blood` | the feed ends with its stream |
| `overview::cmd_overview_usage` | `home/home.blood`, `insight/usage.blood` |  |
| `pod_env::cmd_pod_env` | `panel/env.blood`, `panel/live.blood`, `res/pod_env.blood` |  |
| `pod_env::cmd_reveal_pod_env` | `panel/env.blood`, `panel/live.blood`, `res/pod_env.blood` |  |
| `portforward::cmd_portforward_autostart` | `fwd/fwd.blood`, `fwd/job.blood` |  |
| `portforward::cmd_portforward_delete` | `fwd/job.blood`, `desk/saved_forwards.blood` |  |
| `portforward::cmd_portforward_elsewhere` | `fwd/job.blood`, `shell/forward_session.blood` |  |
| `portforward::cmd_portforward_list` | `fwd/fwd.blood` |  |
| `portforward::cmd_portforward_list_all` | `fwd/fwd.blood` |  |
| `portforward::cmd_portforward_save` | `fwd/job.blood`, `desk/saved_forwards.blood` |  |
| `portforward::cmd_portforward_saved` | `fwd/fwd.blood`, `desk/saved_forwards.blood` |  |
| `portforward::cmd_portforward_start` | `fwd/job.blood`, `shell/forward.blood` |  |
| `portforward::cmd_portforward_start_saved` | `fwd/job.blood`, `shell/forward.blood` |  |
| `portforward::cmd_portforward_stop` | `fwd/fwd.blood` |  |
| `portforward::cmd_service_ports` | `fwd/job.blood`, `shell/forward_resolve.blood` |  |
| `prometheus::cmd_node_disk_usage` | `sheet/live.blood`, `insight/disk.blood` |  |
| `prometheus::cmd_prometheus_status` | `insight/prometheus.blood`, `bits/chart.blood` |  |
| `proxy::cmd_get_cluster_proxy` | `fleet/fleet.blood`, `desk/proxies.blood` |  |
| `proxy::cmd_set_cluster_proxy` | `fleet/fleet.blood`, `desk/proxies.blood` |  |
| `registry_tags::cmd_pod_template_owner` | `panel/images.blood`, `panel/live.blood`, `tags/workload.blood` |  |
| `registry_tags::cmd_registry_tags` | `panel/images.blood`, `panel/live.blood`, `tags/tags.blood` |  |
| `registry_tags::cmd_registry_tags_allow` | `desk/learned.blood`, `sheet/checks.blood`, `panel/images.blood` |  |
| `registry_tags::cmd_registry_tags_check` | `sheet/checks.blood`, `sheet/live.blood` |  |
| `registry_tags::cmd_registry_tags_plan` | `sheet/checks.blood`, `sheet/live.blood` |  |
| `registry_tags::cmd_workload_images` | `panel/live.blood`, `tags/workload_images.blood` |  |
| `resources::cmd_apply_manifests` | `act/create.blood`, `act/manifests.blood`, `act/act.blood` |  |
| `resources::cmd_apply_resource_yaml` | `panel/yaml_edit.blood`, `panel/live.blood`, `res/apply.blood` |  |
| `resources::cmd_delete_resource` | `act/act.blood`, `res/actions.blood` |  |
| `resources::cmd_describe_resource` | `panel/live.blood`, `prefs/prefs.blood`, `res/describe.blood` |  |
| `resources::cmd_get_data_entries` | `panel/data.blood`, `panel/live.blood`, `res/data.blood` |  |
| `resources::cmd_get_related` | `panel/live.blood`, `res/related.blood` |  |
| `resources::cmd_get_resource_detail` | `panel/live.blood`, `res/detail.blood` |  |
| `resources::cmd_get_resource_yaml` | `panel/yaml.blood`, `panel/live.blood` |  |
| `resources::cmd_patch_data` | `panel/data_edit.blood`, `panel/live.blood`, `res/data.blood` |  |
| `resources::cmd_reveal_data_value` | `panel/data.blood`, `panel/live.blood`, `res/data.blood` |  |
| `settings::cmd_get_settings` | `desk/settings_file.blood`, `desk/settings.blood` |  |
| `settings::cmd_set_context_mode` | `win/jobs.blood`, `shell/context_mode.blood` |  |
| `settings::cmd_update_settings` | `win/jobs.blood`, `desk/settings_file.blood` |  |
| `updater::cmd_update_check` | `prefs/updates.blood` |  |
| `updater::cmd_update_install` | `prefs/updates.blood` | opens the page of the release: there is no signed update to install here |
| `usage::cmd_usage_history` | `panel/live.blood`, `insight/usage.blood` |  |
| `watch::cmd_detail_watch` | `panel/live.blood`, `res/detail_watch.blood` |  |
| `watch::cmd_watch_start` | `sheet/live.blood`, `res/watch.blood` |  |
| `watch::cmd_watch_stop` | `sheet/sheet.blood` |  |
| `window::cmd_discard_and_close` | `win/window.blood` |  |
| `window::cmd_open_window` | `win/run.blood`, `win/window.blood` |  |
| `window::cmd_set_unsaved` | `win/window.blood`, `front/front.blood` |  |
| `window::cmd_set_zoom` | `win/run.blood` |  |
| `workload_usage::cmd_workload_usage_history` | `panel/live.blood`, `insight/workload_usage.blood` |  |
| `workloads::cmd_workloads_start` | `home/home.blood`, `home/workloads.blood`, `insight/workloads.blood` |  |
| `workloads::cmd_workloads_stop` | `home/home.blood` | the feed ends with its stream |

## Known differences

What still differs from the original on purpose or because Blood 0.0.26 cannot do it. Bugs of the original that are fixed here are in `BUGS.md`.

- TLS 1.3 only: Blood has no TLS 1.2. A server or proxy that only speaks 1.2 is refused with an error that says so.
- YAML syntax errors in a kubeconfig have other words, at the same place.
- U+2028 and a tab inside `[..]` are accepted in a kubeconfig.
- Watch batches go out 150 ms after their first change.
- `delete` of many objects and the requests for Helm releases go one after the other.
- `Conn.open` tries the addresses of a name in order; it has no quick fall back from IPv6 to IPv4.
- An interactive session sees a new window size within 250 ms, and ending it drops output that had not arrived.
- An answer that is not a list, an object or JSON is refused in the original's words, but only what every object has is checked: `metadata`, its texts, labels, annotations and the year of its times. A `spec` or `status` of the wrong shape reads as empty where the original refuses the whole list of pods, nodes or namespaces.
- An error answer without a `code` keeps its HTTP status, and one that is a list is shown as it came: ` (429)` and `[]` where the original says ` (0)` (bug 33 in `BUGS.md`).
- A field given twice in an object: the original takes the last one, the port the first. An answer with `Transfer-Encoding: identity`: the original waits for ever, the port reads it. A damaged gzip answer has other words, a creation time after the year 2262 has no age instead of `0s`, and the column in an error about a broken text can differ.
- `nauvi watch` says "watch stream failed: " before the reason when its connection breaks.
- The words of TLS and name errors are the original's, to the byte: they name the manual of rustls, which is not used here, and on Linux they are macOS's words for a name that is not found.
- A server that cannot be reached and that the system gives up on before the 30 seconds are over: the error does not end with "(timed out after 30 s)".
- A client key that is not a key fails with Blood's words, not with "failed to parse private key as RSA, ECDSA, or EdDSA".
- `nauvi --build` says that this is the port; the original does not know it.
- The only code that is not Blood is `vendor/pty/pty.c`, 1,006 lines of C of Blood's own package `pty`: `fork` and `exec` for the terminals of the app.
- MCP: a last line without a newline is answered; the original drops it.
- MCP: a number too big for a float in an unknown field gets an answer; a first message that is not `initialize` is shown as it came on stderr.
- Removing a context from a kubeconfig keeps the owner of the file; a flattened kubeconfig lists its fields in another order.

The desktop app, everywhere:

- It is a native window drawn by Blood, not a web view. Text is set by the system, so letter spacing, button widths and a few line breaks differ by a point or two.
- A clicked `nauvi://` link opens in it when macOS gives it the links. With the original installed too, macOS chose the original here: then `open -a target/nauvi.app nauvi://...` does it.
- A link that comes while the app has no window opens in the main one; the original opens another window for its cluster.
- It has a settings folder, a socket, a log and a cache of its own (`com.nauvi.blood`), so it does not see what was set in the original. `nauvi mcp` reads both settings files, the original's only to obey a read-only or protected mode set there.
- It says that it is the port: the title of its windows ends with "nauvi (Blood)", the welcome page and About warn that it is experimental and not for production clusters, About and the diagnostics say "the port to Blood", and Report a bug opens an issue in this repository.
- The update note tells of releases of the original, and opens their page; it does not install anything.
- News from the cluster shows up to 1 second late, and a job that another window started is told after 2 seconds.
- Scrollbars lie over the content; selects are drawn, not the system's; number fields have no arrows; text areas have no resize handle; the Menu key does nothing (Shift+F10 does).
- Nothing blurs behind a dialog, buttons do not shrink when pressed, and the calm water of an empty list is there at once instead of drawing in the first time.
- "Reduce motion" is read from macOS only.

The desktop app, by part:

- YAML editor: no dragging of selected text, no selection in the comparison of two versions, letters that join (Arabic) are drawn apart because each has a cell of its own, Ctrl+arrow moves by word, Chinese and Japanese are always two columns wide, and a search has no look-behind, `\p{..}` or named groups.
- Details: a name too long for two lines is cut in the middle, whole in its tip. Text cannot be selected in the panel (it can be copied with the buttons and menus); long values scroll sideways.
- Logs: a flood of lines waits at its source, so nothing is skipped and there is no "skipped" line; only the text colours of ANSI codes are shown.
- Port-forwards: an address of this machine with letters outside ASCII is refused.
- Tables: the stripe of a row stays at the left when it scrolls sideways; the dialogs for paths are the app's own; a file cannot be dropped into Create.
- Small windows: the window does not get smaller than 760 x 480, and under 1,000 points an open panel covers the table until it is closed (bug 29 in `BUGS.md`). In a window under 640 points high the dock opens at most 40% high. A zoom that would leave the layout less than 760 x 480 waits until the window grows. The header gives up words, never a button: "Also connected", the name of the app, part of the cluster's name, the words of the problem pill, those of the connection.
- Clusters: under about 860 points the catalog narrows its columns instead of scrolling.
- Settings: a change of a Helm repository shows on the Charts page after the next visit or Refresh. Diagnostics have no line about the web view.
- Linux: the package is an archive that `install.sh` unpacks for one user; there is no .deb, .rpm or AppImage, and no apt repository. A Mac with an Intel processor has no build.
- Windows: all tests and the played scripts pass there, in a real window too. Five of the tests end at once: what they check only a Unix has. Not tried: a scaled screen (125% and more), several screens, and the comparison scripts with the original.
