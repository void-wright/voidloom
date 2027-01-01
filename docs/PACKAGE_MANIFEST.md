# PACKAGE_MANIFEST — the inventory of what ships

> Generated 2027-01-01T19:17:41Z from the working tree whose HEAD was `8206afc`
> (the shipped sha is the commit that CARRIES this file -- HEAD's successor, by construction;
> `install/lay_manifest.json`, emitted from the same index, is the file `lay.py` verifies against).
> **The git index is the declaration.** There is no second exclusion list to
> drift from it: a file that must not ship is untracked, so it cannot appear
> here, in the installer's copy set, or in a package. The previous generator
> kept a parallel EXCLUDE set and 8 of the 7 files it named shipped anyway.
> Where each file LANDS on an installed machine is `install/lay_manifest.json`,
> derived from the same index by the same tool (`--lay`).

| | |
|---|---|
| files tracked | 588 |
| files hashed | 588 |
| total bytes | 12515454 |
| tracked but ABSENT on disk | 0 |

## What is in the package, by subsystem

### `organs` — The organism — engine + L2-L5 organ suite  ·  86 files, 5100263 bytes

| file | bytes | sha256 |
|---|---:|---|
| `organs/_self_aware.py` | 13834 | `5e7314b5f98d6d4c` |
| `organs/access_event.py` | 2418 | `4b60f3a03e5048ae` |
| `organs/affect_lighthouse.py` | 31304 | `3c4925f68b0ddb9d` |
| `organs/affect_probe_scan.py` | 34685 | `cf9ba8eb826609d7` |
| `organs/anti_recency.py` | 53441 | `7b8c1f174346c6f7` |
| `organs/approvals_policy.py` | 20070 | `229ab13467f4b318` |
| `organs/arcane_manifest.py` | 72962 | `901ab36d7a533097` |
| `organs/assayer.py` | 34785 | `ceee4e839c382537` |
| `organs/belief_cli.py` | 19741 | `baa4f4d2bc562a3f` |
| `organs/belief_engine.py` | 74751 | `7405a5b004b0f711` |
| `organs/brain_clock.py` | 1944 | `62be8c0542fae70f` |
| `organs/calibration_memory.py` | 47785 | `8d77f620e30911e4` |
| `organs/claude_memory.py` | 235019 | `9ada9926413ea6ac` |
| `organs/claude_memory_lite.py` | 70534 | `8425586438f66705` |
| `organs/cognitive_map.py` | 42185 | `6c6b386dfa36fd56` |
| `organs/communities.py` | 51173 | `6f458ef586651011` |
| `organs/council.py` | 51198 | `0328610ad50ac3e3` |
| `organs/counterfactual_memory.py` | 74831 | `dc2147d6a73d1a7d` |
| `organs/decision_units.py` | 121564 | `d1a5d8823676942e` |
| `organs/dream_ledger.py` | 64337 | `787f3bbde6b71ba8` |
| `organs/dream_pipeline.py` | 132123 | `877e4e099b0b28a1` |
| `organs/dry_plan.py` | 2305 | `fc6ada013afca760` |
| `organs/embed_backfill.py` | 20652 | `8b0c48ed966d9cc3` |
| `organs/embed_resolver.py` | 11081 | `bd2bdc78a60783a8` |
| `organs/embedder_lock.py` | 77465 | `d2e7074d87c71f54` |
| `organs/embedders.lock.json` | 2557 | `6247a9cbb5988828` |
| `organs/embedding_upgrade.py` | 74900 | `d2b08bf446b1ec5e` |
| `organs/engine_pin.py` | 3601 | `6bca803d0791f986` |
| `organs/gap_mapping.py` | 111036 | `0f79754058a0b8d5` |
| `organs/governance.py` | 47312 | `82cfbf6c7c85904b` |
| `organs/gpu_guard.py` | 61396 | `5da409bfacb324ad` |
| `organs/hybrid_retrieval.py` | 88500 | `1e9f88b7619f3ca4` |
| `organs/kind_taxonomy.py` | 31506 | `66359e3e2c901a48` |
| `organs/least_privilege.py` | 6487 | `4f47783b17279dbc` |
| `organs/legacy_aliases.py` | 2684 | `1e5e52668d360a15` |
| `organs/mark_admin.py` | 21668 | `e19dee0327ab9345` |
| `organs/marks.py` | 109304 | `cefbd4bde1305055` |
| `organs/memory_dreaming.py` | 108749 | `a5bd84ad644503f2` |
| `organs/memory_write.py` | 145922 | `f8e23495d70414d0` |
| `organs/model_fetch.py` | 9310 | `22d69be7dfe8c88c` |
| `organs/model_garden.py` | 43256 | `1eb6b1b5e1722a13` |
| `organs/monthly_self_eval.py` | 205920 | `533912547f574219` |
| `organs/organ_run_log.py` | 33277 | `10bcb86d98430639` |
| `organs/organ_yield_sentinel.py` | 53621 | `00f99e20c57fecd5` |
| `organs/own_path.py` | 4904 | `b17db806cb03cc90` |
| `organs/persona_lenses.py` | 41066 | `fefe8455b4998061` |
| `organs/ppr_recall.py` | 19947 | `eba48b3896adf6af` |
| `organs/pre_cognitive_recall.py` | 56184 | `9f2a1d2b00414341` |
| `organs/precognitive_cache_refresh.py` | 10287 | `2f94f83734a68aa9` |
| `organs/procedural_memory.py` | 40065 | `88e113f8770d8bb0` |
| `organs/provenance_graph.py` | 38410 | `74ad108a5ff25122` |
| `organs/quickening.py` | 36462 | `dac3814b19430ac2` |
| `organs/qwen_reranker.py` | 27745 | `2c73a733b78fba5b` |
| `organs/recall_channels.py` | 31168 | `fd24abc64ec4fb83` |
| `organs/recall_diversity.py` | 47097 | `7e46453222abcd76` |
| `organs/recall_explain.py` | 25305 | `e3f436c1600f4700` |
| `organs/row_paths.py` | 3298 | `70dfe5b25dc88b6d` |
| `organs/schema_migrator.py` | 30360 | `4ef01cbfc715124d` |
| `organs/seed_loader.py` | 21280 | `4c10283eb0dd2765` |
| `organs/skill_graduation.py` | 56280 | `1a1b20c36336e43b` |
| `organs/sleep_loop.py` | 116808 | `b9ec78f6fa76df36` |
| `organs/temporal_edges.py` | 108233 | `ce894926dafd9dee` |
| `organs/temporal_rerank.py` | 22794 | `5de01bfecc1c893e` |
| `organs/thinker.py` | 300644 | `62a626b401f50ecb` |
| `organs/thinker_get.py` | 13938 | `d0a12a6de2c25ac8` |
| `organs/thinkers.json` | 29507 | `a61e134ef3e14c5d` |
| `organs/tier_set.py` | 67623 | `7c53816a223f4fb9` |
| `organs/trust_tier.py` | 29916 | `176912a25ac93141` |
| `organs/trust_tier_cli.py` | 10394 | `3e3eaa48a562e129` |
| `organs/void_render.py` | 37676 | `1645da8ca7446aa8` |
| `organs/voidloom_approvals.py` | 121342 | `d0112a5525950fd3` |
| `organs/voidloom_banner.py` | 104663 | `c77da55a22c6ed4a` |
| `organs/voidloom_canary.py` | 114895 | `26b3e2e327173d3b` |
| `organs/voidloom_device.py` | 83276 | `b1863c0a0eb1669b` |
| `organs/voidloom_env.py` | 24892 | `7f5cc79c327efa06` |
| `organs/voidloom_heartbeat.py` | 37464 | `7142ec7ccf30467b` |
| `organs/voidloom_hooks_status.py` | 421983 | `dea6aadf025d5591` |
| `organs/voidloom_instructions.py` | 71837 | `4693b31db00276be` |
| `organs/voidloom_manifest.py` | 22490 | `31460c86fdc96cca` |
| `organs/voidloom_persona.py` | 31352 | `979f5c728db8d122` |
| `organs/voidloom_preamble.py` | 164310 | `24125cc905ccc670` |
| `organs/warden.py` | 16663 | `01a5abc098ce4454` |
| `organs/website_memory.py` | 40156 | `e87355c7fc8ff4d7` |
| `organs/whisper_network.py` | 45991 | `843644956ee4f5fb` |
| `organs/wizard_config.py` | 43436 | `43011ee4d42a4523` |
| `organs/wizard_paths.py` | 4929 | `0914c6bdd64b9937` |

### `voidloom` — The CLI facade  ·  301 files, 4137758 bytes

| file | bytes | sha256 |
|---|---:|---|
| `voidloom/README.md` | 16605 | `9846ac569c4671bb` |
| `voidloom/__init__.py` | 1779 | `fe4d940bdefdc938` |
| `voidloom/__main__.py` | 1074 | `d8156475ff841b2c` |
| `voidloom/_agent_context.py` | 26936 | `16751eb4f2406daa` |
| `voidloom/_approvals_faces.py` | 43320 | `2a158226d5a9ccd5` |
| `voidloom/_batch.py` | 17565 | `a63f794d60549698` |
| `voidloom/_bootstrap.py` | 22960 | `694d6dd433948973` |
| `voidloom/_facade.py` | 50526 | `07d28c9b70ac4227` |
| `voidloom/_guard.py` | 11725 | `0d6a7d8bd2f64bfd` |
| `voidloom/_paths.py` | 7033 | `5f57adf74a3c76f5` |
| `voidloom/_start.py` | 1690 | `65fca4a1cc885c05` |
| `voidloom/cli.py` | 211265 | `f8b42474fa646f59` |
| `voidloom/tests/__init__.py` | 29 | `c00b7e2467584fad` |
| `voidloom/tests/_owned_brain.py` | 4509 | `e550d2b14985ecb6` |
| `voidloom/tests/_thinker_fakes.py` | 15314 | `7fad99c00a3b061e` |
| `voidloom/tests/_thinker_gemini_fake.py` | 10414 | `f573c49ac6eaa4f5` |
| `voidloom/tests/_wall_brain.py` | 12316 | `2e6ad565255fb0bf` |
| `voidloom/tests/conftest.py` | 10411 | `37a08850c815bed6` |
| `voidloom/tests/fixtures/claude_2_1_287_tool_call_unparsed.json` | 3665 | `8fc8387ca64a6711` |
| `voidloom/tests/fixtures/fakesmi_card_dropped/nvidia-smi` | 752 | `517fe6d7900c1d3d` |
| `voidloom/tests/fixtures/fakesmi_one_card/nvidia-smi` | 649 | `ed339e740adfc7d9` |
| `voidloom/tests/fixtures/fakesmi_segfault/nvidia-smi` | 129 | `563ac827abae59de` |
| `voidloom/tests/harness/README.md` | 3514 | `9d572f2f3792cb87` |
| `voidloom/tests/harness/c2_install_schema_suite.py` | 19152 | `48cf8c6741611e64` |
| `voidloom/tests/harness/c3_one_installer_suite.py` | 11688 | `ad6dd04d661309fd` |
| `voidloom/tests/harness/c4_planner_applier_suite.py` | 16657 | `33d6dc9ff931b22d` |
| `voidloom/tests/harness/c5_self_report_suite.py` | 9431 | `1948605ef36132da` |
| `voidloom/tests/harness/c6_anchor_suite.py` | 8908 | `e99194b9618e0829` |
| `voidloom/tests/harness/c7_writer_and_claim_suite.py` | 7534 | `9764d90d933990ae` |
| `voidloom/tests/harness/canary_r8_notice.py` | 13802 | `a37c716963247e4e` |
| `voidloom/tests/harness/cli_install_suite.py` | 103577 | `43b69a864bd0dafa` |
| `voidloom/tests/harness/mutation_matrix.py` | 81233 | `72851db1d1cd9aed` |
| `voidloom/tests/harness/outside_target_diff.py` | 36226 | `8a2c36eb5f8fc847` |
| `voidloom/tests/harness/property_battery_16_install.py` | 31627 | `1067b6c358dc43d9` |
| `voidloom/tests/harness/run_all.py` | 5792 | `ecc5b27cfa5dc5e6` |
| `voidloom/tests/test_a_centroid_is_not_embedding_work.py` | 3458 | `6b755695078e137d` |
| `voidloom/tests/test_a_damaged_row_stops_nothing.py` | 2884 | `012ee5647ea4b895` |
| `voidloom/tests/test_a_named_database_names_no_program.py` | 9162 | `70fba30c0456c2a5` |
| `voidloom/tests/test_a_stamp_is_not_a_lock.py` | 18151 | `1731132406a31c22` |
| `voidloom/tests/test_accelerator_table.py` | 49518 | `e0d1594d990b4ec3` |
| `voidloom/tests/test_affect_lighthouse_ddl_names_r2.py` | 1029 | `24af95d79420d7eb` |
| `voidloom/tests/test_approvals_faces.py` | 7516 | `c8c58ca5f1bf872a` |
| `voidloom/tests/test_approvals_policy_d26.py` | 24426 | `70789957f5fe43c6` |
| `voidloom/tests/test_approvals_verdict_is_derived.py` | 4536 | `629774aa889e2bb3` |
| `voidloom/tests/test_arcane_manifest_r3.py` | 11990 | `cefb1c436dcd1ffb` |
| `voidloom/tests/test_attach_db.py` | 21508 | `2ef4995572bb2d0c` |
| `voidloom/tests/test_attached_and_offline_installs.py` | 7393 | `4988ec653ff708df` |
| `voidloom/tests/test_backfill_counts_stamps.py` | 7042 | `bf0bc1dcffb4bd19` |
| `voidloom/tests/test_batch.py` | 24541 | `787ab8d29980937f` |
| `voidloom/tests/test_belief_authorship_d26.py` | 14168 | `f200244d800ce308` |
| `voidloom/tests/test_belief_pair_counts_r2.py` | 1474 | `303248c5329ebf9e` |
| `voidloom/tests/test_belief_quarantine_r1.py` | 17346 | `6733b724413fec53` |
| `voidloom/tests/test_brain_busy_wait_r3.py` | 12632 | `5f206fb97833533e` |
| `voidloom/tests/test_brain_file_mode.py` | 2802 | `2c856469605db161` |
| `voidloom/tests/test_brain_keyed_locks_r3g3.py` | 22851 | `a9cbe8d647f1094e` |
| `voidloom/tests/test_capability_names_the_shipped_tier.py` | 3663 | `1de8b791afd3c1d9` |
| `voidloom/tests/test_centroid_stamp.py` | 15892 | `fcfa240497ded3aa` |
| `voidloom/tests/test_centroid_survives_a_change_of_vectors.py` | 7835 | `8e22ce55ca9c2e1a` |
| `voidloom/tests/test_channels_read_the_search_set.py` | 3423 | `40121be92eb2cc6e` |
| `voidloom/tests/test_codex_hook_fires_on_resume_d26.py` | 10567 | `486166b342a0a461` |
| `voidloom/tests/test_cognitive_map_degree_cost_d26.py` | 4187 | `5875111fc486ec70` |
| `voidloom/tests/test_community_epochs_are_pruned.py` | 4948 | `e8e52b80269bb7ff` |
| `voidloom/tests/test_compat_and_version_json.py` | 10842 | `2079947275c90250` |
| `voidloom/tests/test_config_default_tier.py` | 2799 | `620770094c825271` |
| `voidloom/tests/test_consumers_read_the_search_set.py` | 10068 | `5deb699d212fa508` |
| `voidloom/tests/test_counterfactual_busy_rN.py` | 3868 | `73db1eba9964349c` |
| `voidloom/tests/test_counterfactual_reply_r3.py` | 6482 | `df9b54c38ad7c631` |
| `voidloom/tests/test_cpu_answer_hides_every_card.py` | 7499 | `29e588f3c60a8788` |
| `voidloom/tests/test_cron_follows_xdg.py` | 1691 | `2bc9f8ab0f146633` |
| `voidloom/tests/test_cron_roster.py` | 28714 | `4a477ae0886e05b5` |
| `voidloom/tests/test_cross_tier.py` | 10741 | `a3cd65e348dd4577` |
| `voidloom/tests/test_cuda_no_device_guard.py` | 9966 | `cbf77207426df874` |
| `voidloom/tests/test_derived_layer.py` | 21203 | `aff463b0000b26b7` |
| `voidloom/tests/test_derived_layer_surfaces.py` | 4586 | `32ace4b5f2f308ec` |
| `voidloom/tests/test_device_ambient_empty.py` | 7014 | `ae1a617c127529d8` |
| `voidloom/tests/test_digest_has_one_encoder.py` | 2211 | `a5a3e06dc7cc8f7d` |
| `voidloom/tests/test_display_card_never_the_fallback.py` | 13333 | `82f23745f6af1350` |
| `voidloom/tests/test_docs_name_real_paths.py` | 13642 | `e0aafc370c98f39d` |
| `voidloom/tests/test_docs_name_the_keyword_verdict.py` | 1631 | `4a34ec4d4f850f30` |
| `voidloom/tests/test_docs_state_the_lock_rules.py` | 6577 | `b90d1a79a4dbf4e2` |
| `voidloom/tests/test_doctor_brain_verdict.py` | 21763 | `5fe2c89f7076ddd8` |
| `voidloom/tests/test_doctor_cpu_only_truth_r2.py` | 1789 | `3e963d8c1954d319` |
| `voidloom/tests/test_doctor_prints_the_peft_pin.py` | 1177 | `db4cec867d98158d` |
| `voidloom/tests/test_doctor_reads_what_recall_reads.py` | 6252 | `74356844036b7db2` |
| `voidloom/tests/test_dream_lane_r3.py` | 10718 | `f8ca59901150588f` |
| `voidloom/tests/test_dream_llm_failure_visible.py` | 15859 | `9aaff66cf05fd4fe` |
| `voidloom/tests/test_dream_night_names_a_failed_phase.py` | 4635 | `2cb86bc5d89a620b` |
| `voidloom/tests/test_dream_reply_echo_rN.py` | 4705 | `3cebd7d9a1a64b27` |
| `voidloom/tests/test_dream_reply_shape_r3.py` | 12184 | `b8e755651a0f7ae8` |
| `voidloom/tests/test_dream_units_do_not_race.py` | 4433 | `87671a0bae28d468` |
| `voidloom/tests/test_dream_watch_unconfigured_r2.py` | 1498 | `bce1e4d75dce79ed` |
| `voidloom/tests/test_dream_windows_are_utc.py` | 4412 | `f8268a27a30ee5e9` |
| `voidloom/tests/test_dreamfix_r2w2a.py` | 38506 | `d1fc63957206abb3` |
| `voidloom/tests/test_dreamfix_tranche_a.py` | 49592 | `ac828b36b748b240` |
| `voidloom/tests/test_dreaming_starved_r1.py` | 7060 | `888848a8cc53e96a` |
| `voidloom/tests/test_edge_decay_idempotent_r2.py` | 6853 | `0856a5cd52e0e2c0` |
| `voidloom/tests/test_edge_decay_repair_r2d.py` | 12088 | `f11bcc716ead2301` |
| `voidloom/tests/test_edge_decay_retires_r2d.py` | 8536 | `e02347b289a12a4c` |
| `voidloom/tests/test_edge_retire_readers_writers_r2d.py` | 12353 | `d6752d4b2e2d7720` |
| `voidloom/tests/test_embedder_lock.py` | 41431 | `91fccf69e143887c` |
| `voidloom/tests/test_embedding_provenance.py` | 47949 | `bafb18b3076b0f44` |
| `voidloom/tests/test_embedding_upgrade_verbs.py` | 10779 | `a8e73b1c50408940` |
| `voidloom/tests/test_enacted_proposals_await_work.py` | 4978 | `38cf657cbda471ab` |
| `voidloom/tests/test_encoder_absent_every_surface.py` | 19034 | `a5a55e06f1ce6a4a` |
| `voidloom/tests/test_encoder_follows_the_connection.py` | 4626 | `d0c37c2aa8f347dc` |
| `voidloom/tests/test_encoder_tier_is_bijective.py` | 11497 | `535f0e1c0e57a6ee` |
| `voidloom/tests/test_engine_reads_the_search_set.py` | 32916 | `fb200b19a5044add` |
| `voidloom/tests/test_engine_strips_like_5_1_2.py` | 7871 | `069d1950b6e7be7e` |
| `voidloom/tests/test_env_file_mode_follows_symlink.py` | 5084 | `d5df32f5ac8290f7` |
| `voidloom/tests/test_env_file_path_is_curated.py` | 4651 | `f7d4f5258ebd5cf6` |
| `voidloom/tests/test_env_file_reader.py` | 112024 | `b594afd253b5038a` |
| `voidloom/tests/test_env_sidecar_discovery.py` | 8371 | `86acb3159b1d2b62` |
| `voidloom/tests/test_every_armed_unit_has_a_dry_run.py` | 5001 | `e49840549c10e78e` |
| `voidloom/tests/test_export_names_unverified_text.py` | 8421 | `b637547ecac6f18a` |
| `voidloom/tests/test_first_night_is_derived.py` | 10458 | `2b9b097840fdfcaf` |
| `voidloom/tests/test_foreign_folder.py` | 41419 | `561205025a881309` |
| `voidloom/tests/test_front_door_refusals.py` | 4916 | `1c2cf686f6e3efda` |
| `voidloom/tests/test_fts_any_word.py` | 9287 | `7c6676405f55cef5` |
| `voidloom/tests/test_fts_lone_punctuation_r2.py` | 962 | `f07d0702b995c511` |
| `voidloom/tests/test_gap_research_non_answer_r1.py` | 7752 | `6eaaa464c8a7cb58` |
| `voidloom/tests/test_garden_loads_from_the_local_cache.py` | 2332 | `8888ec9ef8cc1f98` |
| `voidloom/tests/test_generic_naming_r1.py` | 24903 | `feb6e9283a101234` |
| `voidloom/tests/test_generic_personas.py` | 10528 | `d0fce241e0aa7ba9` |
| `voidloom/tests/test_gpu_display_declared.py` | 6998 | `4788f84581ed97bf` |
| `voidloom/tests/test_gpu_guard_single_card_is_never_the_display.py` | 6820 | `1473331c071d0280` |
| `voidloom/tests/test_hard_delete_finishes.py` | 14868 | `1ebee4590eb415a7` |
| `voidloom/tests/test_hard_delete_leaves_nothing.py` | 8248 | `8e8b7fc8c2849701` |
| `voidloom/tests/test_hard_delete_touches_only_copies.py` | 15132 | `756e9c9d696292fc` |
| `voidloom/tests/test_heartbeat_headless_d26.py` | 7546 | `b4301eda25d08068` |
| `voidloom/tests/test_help_is_lazy.py` | 2965 | `43a182c8d0f64b29` |
| `voidloom/tests/test_hf_cache_one_resolver.py` | 5613 | `e539204c11016996` |
| `voidloom/tests/test_hidden_cuda_probe_r1.py` | 3921 | `c2a70343a42ff847` |
| `voidloom/tests/test_hook_counts_tokens_offline.py` | 3918 | `f531c3a77bb5a384` |
| `voidloom/tests/test_init_applies_skill_graduation.py` | 3693 | `67fe70dd8f43b0f3` |
| `voidloom/tests/test_init_prelock_snapshot.py` | 5715 | `20bbad9132d47a79` |
| `voidloom/tests/test_install_stops_and_says_why.py` | 23227 | `474ccf96583a5fbf` |
| `voidloom/tests/test_installer_accelerator.py` | 40526 | `9a64dfb7b1d3d16b` |
| `voidloom/tests/test_installer_counts_an_unreadable_card.py` | 5518 | `9d2ac671b1affb40` |
| `voidloom/tests/test_installer_literals.py` | 13974 | `f3497e7a1d314520` |
| `voidloom/tests/test_installer_marks_what_it_creates.py` | 8490 | `d7f73eb5782cc532` |
| `voidloom/tests/test_installer_questions.py` | 37609 | `764af8ede1695d23` |
| `voidloom/tests/test_installer_reads_lock_first.py` | 15174 | `b36578d73e2cc780` |
| `voidloom/tests/test_installer_refusal_cause_r3.py` | 5461 | `c48aaf571d81485e` |
| `voidloom/tests/test_installer_residue.py` | 8996 | `be6def9e1a41f20b` |
| `voidloom/tests/test_installer_seed_choice_r3.py` | 9950 | `ef007d74d4c96acd` |
| `voidloom/tests/test_instructions_refresh_r3.py` | 24687 | `0356e53afb1ae379` |
| `voidloom/tests/test_launchd_prefix_agrees.py` | 2910 | `dc805052bb4c7596` |
| `voidloom/tests/test_lay_manifest.py` | 32640 | `7ead8a9e95d0041c` |
| `voidloom/tests/test_leak_clean.py` | 11453 | `360ba48a2b90d5f9` |
| `voidloom/tests/test_leak_gate.py` | 9858 | `85558a868799daee` |
| `voidloom/tests/test_legacy_hint_words.py` | 1373 | `b9a8d618e216e958` |
| `voidloom/tests/test_lite_and_fetch_behaviours.py` | 8846 | `454377498ccfeba7` |
| `voidloom/tests/test_lock_refusals_name_the_fault.py` | 3013 | `c728636f6e615b0a` |
| `voidloom/tests/test_lock_table_checked_once.py` | 7210 | `49e62fa66d81eb92` |
| `voidloom/tests/test_lock_unmarked_is_typed.py` | 5429 | `050edb0a33e0a8a5` |
| `voidloom/tests/test_locked_reads_stay_cheap.py` | 3991 | `d40cddc8b2ee26ef` |
| `voidloom/tests/test_lockless_coverage_counts_reach.py` | 3522 | `f09973179c0334df` |
| `voidloom/tests/test_lost_lock.py` | 7458 | `e0aa8ccc55845c62` |
| `voidloom/tests/test_lost_lock_every_reader.py` | 18153 | `2c57fad02d75dbff` |
| `voidloom/tests/test_lost_lock_install_readers.py` | 7824 | `a7f152939d1f2500` |
| `voidloom/tests/test_manifest_lays_no_tests.py` | 5030 | `9ab8c613bb1645a3` |
| `voidloom/tests/test_marks_answers.py` | 15843 | `dfc4be2c34e0fede` |
| `voidloom/tests/test_marks_dedup_seed.py` | 5455 | `8f2bb21f96474555` |
| `voidloom/tests/test_marks_disk_full.py` | 7233 | `f946efa6baf9aae6` |
| `voidloom/tests/test_marks_dispatch.py` | 7564 | `d57428c9eb3fc979` |
| `voidloom/tests/test_marks_every_reader_is_classified.py` | 24904 | `8e2f0b1356c8710d` |
| `voidloom/tests/test_marks_every_writer_is_classified.py` | 10811 | `ca75f92965daa821` |
| `voidloom/tests/test_marks_numbers.py` | 5654 | `fb73975b4861285a` |
| `voidloom/tests/test_marks_readers.py` | 15154 | `057f5bd748ed2660` |
| `voidloom/tests/test_marks_repair.py` | 22498 | `25330afae1bf323c` |
| `voidloom/tests/test_marks_schema.py` | 17668 | `0085fb6f93e5a4ea` |
| `voidloom/tests/test_marks_surfaces.py` | 24046 | `dbc3fd31ba290521` |
| `voidloom/tests/test_migration_041_plain_sql_release_r2.py` | 4209 | `fc4edf7319aaea4a` |
| `voidloom/tests/test_migrations_042_045.py` | 12721 | `427326fce122e1d4` |
| `voidloom/tests/test_missing_compute_card_reads_degraded.py` | 6975 | `cb9da9004849e328` |
| `voidloom/tests/test_models_present_is_this_brains.py` | 9433 | `6b0e351cadd27c2b` |
| `voidloom/tests/test_names_confined.py` | 27384 | `da6e0d273e61b8b8` |
| `voidloom/tests/test_names_edges.py` | 15295 | `5b8c361192ff69d8` |
| `voidloom/tests/test_no_test_file_is_gitignored.py` | 1809 | `7bd5fc023edd020e` |
| `voidloom/tests/test_nothing_private_left_open.py` | 2630 | `d327239c96c22cfd` |
| `voidloom/tests/test_nothing_re_points_a_brain.py` | 7747 | `3c1186c776e089f6` |
| `voidloom/tests/test_notice_claim_holds.py` | 6688 | `2d70862f629b569a` |
| `voidloom/tests/test_nvidia_smi_off_path.py` | 11289 | `ced91e9e5364c2fa` |
| `voidloom/tests/test_organ_posture.py` | 6220 | `921573bfde2081b3` |
| `voidloom/tests/test_organ_selfchecks.py` | 10952 | `d3a0babc96bc753f` |
| `voidloom/tests/test_organ_yield_exit_codes.py` | 14391 | `82d92c7335c026a2` |
| `voidloom/tests/test_outside_target_diff.py` | 54049 | `1619158bb90391f8` |
| `voidloom/tests/test_persona_forge.py` | 23899 | `38208ba2c18f0d9c` |
| `voidloom/tests/test_policy_decisions_are_shown.py` | 4545 | `cc0370b428d2a210` |
| `voidloom/tests/test_preflight_model_cache_r2.py` | 6695 | `902caf53d37a49df` |
| `voidloom/tests/test_preflight_upgrades_pip_r2.py` | 1738 | `5d0369a1088c1ebe` |
| `voidloom/tests/test_preflight_verb.py` | 2694 | `fab053d8ac241306` |
| `voidloom/tests/test_ps1_lays_a_brain.py` | 5776 | `11f77b5c23f3df5c` |
| `voidloom/tests/test_ps1_precache_by_pin.py` | 6735 | `168f613a0cb0a548` |
| `voidloom/tests/test_ps1_reembed_stamped.py` | 4460 | `571264a55d17f455` |
| `voidloom/tests/test_ps1_refused_brain.py` | 6860 | `eee475850933d762` |
| `voidloom/tests/test_ps1_stops_and_says_why.py` | 9876 | `2c6be7468e2559cf` |
| `voidloom/tests/test_qwen_revision_pinned.py` | 3887 | `ad2c57e0c5c3551a` |
| `voidloom/tests/test_raptor_one_node_per_group.py` | 5604 | `37b166735e6aed33` |
| `voidloom/tests/test_re_embed_prelock.py` | 16147 | `61a6585956c3fe6f` |
| `voidloom/tests/test_read_never_fetches.py` | 7232 | `74534555cb0f5a40` |
| `voidloom/tests/test_readers_age_on_the_brain_clock.py` | 6969 | `18162279373715ad` |
| `voidloom/tests/test_readers_count_the_brains_table.py` | 7747 | `1bec17ce2bc31b16` |
| `voidloom/tests/test_readers_lock_first.py` | 8699 | `2c622570e4347fd4` |
| `voidloom/tests/test_recall_carries_coverage.py` | 11053 | `24d4f4ba01deb761` |
| `voidloom/tests/test_recall_model_refusal.py` | 16383 | `f500425e134b3860` |
| `voidloom/tests/test_recall_topk_after_placement.py` | 3824 | `b697d7b65e0fd52a` |
| `voidloom/tests/test_refusals_name_the_way_out.py` | 37968 | `31098697867fea88` |
| `voidloom/tests/test_release_121.py` | 20715 | `868f7714867e6740` |
| `voidloom/tests/test_release_130.py` | 14344 | `b7386f5055598e8a` |
| `voidloom/tests/test_release_check_reads_its_own_row.py` | 2414 | `8586fe740f8700fa` |
| `voidloom/tests/test_release_gates_execute.py` | 3803 | `e8ae84f6b38ab25e` |
| `voidloom/tests/test_reranker_gate.py` | 27921 | `77c41f4d1b428239` |
| `voidloom/tests/test_reranker_pin_at_load.py` | 13517 | `76619b56a513715e` |
| `voidloom/tests/test_run_ledger_settles_in_flight_runs.py` | 10364 | `0e4486be39b0300a` |
| `voidloom/tests/test_run_log_follows_the_writer.py` | 4515 | `68ae69676126998d` |
| `voidloom/tests/test_run_log_observe_refuses_cleanly.py` | 3620 | `0665f7d90b7a3480` |
| `voidloom/tests/test_schema_migrator.py` | 8188 | `6aa0410c65f897ea` |
| `voidloom/tests/test_search_set_foreign_stamps.py` | 9430 | `56e9d71dc5da5e88` |
| `voidloom/tests/test_seed_anchor_delta.py` | 19453 | `6b97c55bff94c3ad` |
| `voidloom/tests/test_seed_delete_and_lock_read.py` | 4790 | `ff332b527c29a64e` |
| `voidloom/tests/test_seed_delete_stays_deleted.py` | 2406 | `2b4d6431006cae5d` |
| `voidloom/tests/test_seed_doctrine_and_denylist.py` | 12192 | `aee753312feb6a74` |
| `voidloom/tests/test_seed_load_is_one_transaction.py` | 11452 | `88b9ec8c64b8a500` |
| `voidloom/tests/test_self_check_lockless_never_loads.py` | 4522 | `2bb70a66fa7664af` |
| `voidloom/tests/test_self_check_models_lock.py` | 4278 | `40ce1e1805941fda` |
| `voidloom/tests/test_self_check_recall_gate.py` | 19142 | `fe8da6376a20c5cb` |
| `voidloom/tests/test_self_check_scale.py` | 7970 | `1f90a2e72b949c63` |
| `voidloom/tests/test_self_check_seed_scope_r3.py` | 15061 | `fa7f001f0c98be46` |
| `voidloom/tests/test_self_eval_counts_its_own_fires_d26.py` | 2182 | `21f022651716a9c2` |
| `voidloom/tests/test_sentinel_live_run_r2.py` | 7816 | `1846f74567a4003a` |
| `voidloom/tests/test_sentinel_sleep_runs_r1.py` | 12467 | `76e8e3c731a4ad7d` |
| `voidloom/tests/test_side_stores_load_by_pin.py` | 5211 | `a0463b7abe996243` |
| `voidloom/tests/test_skills_conform.py` | 3810 | `9540370ed866c0a7` |
| `voidloom/tests/test_skip_is_not_success_r3g3.py` | 14612 | `712de358722adec4` |
| `voidloom/tests/test_sleep_catch_up_verb.py` | 3143 | `72a16ab29090aae0` |
| `voidloom/tests/test_sleep_loop_brain_lock_r3.py` | 12800 | `60d19e34fd22831c` |
| `voidloom/tests/test_sleep_loop_unit_tests_r3g3.py` | 2379 | `f9917dcdc6a9b6ac` |
| `voidloom/tests/test_sleep_loop_unstallable_r1.py` | 32083 | `15f584b671fdd571` |
| `voidloom/tests/test_sleep_self_test_offline.py` | 6080 | `cac413a6355b3a7e` |
| `voidloom/tests/test_stamp_weights_hash.py` | 13172 | `ed8e4af2dbfde798` |
| `voidloom/tests/test_status_inspect_export.py` | 22468 | `275efc45aae1efb4` |
| `voidloom/tests/test_stranger_tier1_upgrade.py` | 89740 | `992c2e1a1678ccd4` |
| `voidloom/tests/test_suite_children_have_no_terminal.py` | 2046 | `5ca230c2de180a5d` |
| `voidloom/tests/test_suite_is_portable.py` | 5091 | `5925f8ad9985a8f9` |
| `voidloom/tests/test_thinker_bounded_capture.py` | 15199 | `66430b5e316262a7` |
| `voidloom/tests/test_thinker_canary_findings.py` | 7713 | `57db3cddbb1a64b2` |
| `voidloom/tests/test_thinker_command_template.py` | 17563 | `055ea278355330a4` |
| `voidloom/tests/test_thinker_credential_resolver.py` | 8950 | `c81d050cd2245f4f` |
| `voidloom/tests/test_thinker_gemini_login.py` | 9640 | `0b3ccce5e47ace0e` |
| `voidloom/tests/test_thinker_gemini_r1fix.py` | 12644 | `6c0bfab35c2c6f94` |
| `voidloom/tests/test_thinker_gemini_seam.py` | 27117 | `5b3e15ed23d3cc45` |
| `voidloom/tests/test_thinker_get_catalog.py` | 8728 | `43fec79c4b0992a9` |
| `voidloom/tests/test_thinker_get_cleanroom.py` | 13650 | `07d80d592f90575d` |
| `voidloom/tests/test_thinker_get_gemini.py` | 5376 | `448137b1571ae419` |
| `voidloom/tests/test_thinker_instruction_free.py` | 7990 | `847e46da3e881577` |
| `voidloom/tests/test_thinker_iteration2.py` | 9714 | `47a33449ad5b4d41` |
| `voidloom/tests/test_thinker_login.py` | 8318 | `b6ce6dc9f906796f` |
| `voidloom/tests/test_thinker_m13_host_units.py` | 11078 | `5bf31391bbad5915` |
| `voidloom/tests/test_thinker_off_unconfigured_r2.py` | 7308 | `04f59ff75839bd40` |
| `voidloom/tests/test_thinker_organ_parsers.py` | 14223 | `9c4a6df4f5f9aa0d` |
| `voidloom/tests/test_thinker_posture.py` | 10015 | `cb2f40f0c0ae6471` |
| `voidloom/tests/test_thinker_probe_wording.py` | 6774 | `9e2d11a288b64bcc` |
| `voidloom/tests/test_thinker_r3_first_try.py` | 17186 | `38dafe32f82eae6f` |
| `voidloom/tests/test_thinker_r3_http_deadline.py` | 6299 | `3b439148af3ba19a` |
| `voidloom/tests/test_thinker_r3_screen_v7.py` | 11191 | `1b38c5e7a49e15e1` |
| `voidloom/tests/test_thinker_r3_unit_readers.py` | 7587 | `2ddc04384e1e2c71` |
| `voidloom/tests/test_thinker_record_and_set.py` | 14444 | `0306c9713d382856` |
| `voidloom/tests/test_thinker_reply_screen_r2.py` | 18640 | `9759e38eb995f67b` |
| `voidloom/tests/test_thinker_retirements.py` | 15107 | `15d1d0fe10340ffa` |
| `voidloom/tests/test_thinker_round2_low_items.py` | 18263 | `d4339cf3c29eeb17` |
| `voidloom/tests/test_thinker_seam_gate.py` | 10470 | `425d70e90f7d4f91` |
| `voidloom/tests/test_thinker_text_posture_max_turns_rN.py` | 8768 | `db67f4527eee0cd6` |
| `voidloom/tests/test_thinker_tool_attempt_rP.py` | 11379 | `2d5d57e5e897f062` |
| `voidloom/tests/test_thinker_typed_errors.py` | 13273 | `e833158af8e4a57a` |
| `voidloom/tests/test_tier0_alone_is_a_brain.py` | 10878 | `3518d31676e81652` |
| `voidloom/tests/test_tier0_carries_coverage.py` | 11804 | `30ffd521f5e17d6a` |
| `voidloom/tests/test_tier0_context.py` | 6213 | `a4d85105badc200f` |
| `voidloom/tests/test_tier0_degrade_on_model_absent.py` | 8394 | `5cc3315ecb4036ef` |
| `voidloom/tests/test_tier0_only_binds_the_runtime.py` | 3394 | `287f82c8bf876711` |
| `voidloom/tests/test_tier1_ambient.py` | 151524 | `7ed8bee5e5ab60d0` |
| `voidloom/tests/test_tier1_route_for_a_brain_with_memories.py` | 15369 | `d7b79100515d797a` |
| `voidloom/tests/test_tier_set.py` | 30383 | `ac51437602f5b332` |
| `voidloom/tests/test_tier_switch_owns_the_env.py` | 8738 | `2e55055fd5db0f9e` |
| `voidloom/tests/test_tier_verbs_tell_the_whole_story.py` | 9345 | `bac97880aad95ab9` |
| `voidloom/tests/test_unreadable_lockless_brain_says_tier_unresolved.py` | 4305 | `fdf502d7c7bd9cb0` |
| `voidloom/tests/test_upgrade_embeds_nothing_unasked.py` | 5578 | `f4c7665cc113f5f2` |
| `voidloom/tests/test_voidloom.py` | 38120 | `4898a122cf0a6c63` |
| `voidloom/tests/test_wall_dedup_unreadable.py` | 6863 | `6dad234ff493669a` |
| `voidloom/tests/test_wall_derived_inherit.py` | 17563 | `2499082dd5355978` |
| `voidloom/tests/test_wall_dispatch.py` | 9907 | `5045b99286db7444` |
| `voidloom/tests/test_wall_forget.py` | 4522 | `d431cbb3f03d5970` |
| `voidloom/tests/test_wall_framing.py` | 12111 | `cf6f8ae0199cc0ed` |
| `voidloom/tests/test_wall_no_query_text.py` | 10515 | `552587dcb1d99419` |
| `voidloom/tests/test_wall_race.py` | 4796 | `e476f5f3b6674721` |
| `voidloom/tests/test_wall_store_marks.py` | 16169 | `7b4a40472ef650ee` |
| `voidloom/tests/test_website_store_stamps.py` | 8758 | `177dee58bdbab780` |
| `voidloom/tests/test_windows_scripts_encoding.py` | 3585 | `7407c0787dd07272` |
| `voidloom/tests/test_writers_stamp_utc.py` | 6404 | `7c096f5dd2e0ed3a` |
| `voidloom/voidloom` | 5424 | `7ace463892abf2cd` |
| `voidloom/voidloom.cmd` | 2901 | `b7a1e55d024ea118` |

### `migrations` — Schema + additive migrations  ·  43 files, 195790 bytes

| file | bytes | sha256 |
|---|---:|---|
| `migrations/migration_001_fts5.sql` | 6078 | `023c2f16506c40e3` |
| `migrations/migration_002_kind_taxonomy.sql` | 4463 | `a6d3babb09f6ac5b` |
| `migrations/migration_003_temporal_edges.sql` | 2944 | `9f4e5d30a05e6e9a` |
| `migrations/migration_004_procedural_memory.sql` | 1634 | `a7bf2fbeda38b496` |
| `migrations/migration_005_sleep_loop.sql` | 1790 | `7e8f432665601914` |
| `migrations/migration_006_persona_lenses.sql` | 1604 | `eb63464fcd55dd12` |
| `migrations/migration_007_skill_graduation.sql` | 2531 | `ef15d147ded663ee` |
| `migrations/migration_008_anti_recency.sql` | 2242 | `60583c968886f2ba` |
| `migrations/migration_009_whisper_network.sql` | 2672 | `235206247e7cba8e` |
| `migrations/migration_010_provenance_graph.sql` | 3060 | `dc482061ddf4d69c` |
| `migrations/migration_011_cognitive_map.sql` | 1065 | `a38fe7b0ce0b6530` |
| `migrations/migration_012_cross_tier_bridges.sql` | 2201 | `69174d1ef4c374ad` |
| `migrations/migration_013_embedding_upgrade.sql` | 1485 | `b824a6857f13c19d` |
| `migrations/migration_014_calibration_memory.sql` | 3378 | `d5b85066e43278e8` |
| `migrations/migration_015_gap_mapping.sql` | 4406 | `b65a58851b58e11a` |
| `migrations/migration_016_pre_cognitive_recall.sql` | 1407 | `12dc7a6222fdcf44` |
| `migrations/migration_017_dreaming.sql` | 3648 | `f004f517832bb7c2` |
| `migrations/migration_018_council.sql` | 3620 | `41dd28aa5ea693ea` |
| `migrations/migration_019_counterfactual.sql` | 4972 | `dd67a51c1df00dde` |
| `migrations/migration_020_arcane_manifest.sql` | 3163 | `1631826006c7b2a3` |
| `migrations/migration_021_self_eval.sql` | 3362 | `217b8b0d041c7dd8` |
| `migrations/migration_022_bridge_tiers_and_scope.sql` | 2783 | `26f0b0e5e9aa1896` |
| `migrations/migration_023_belief_engine.sql` | 8230 | `3c0a69b25161071b` |
| `migrations/migration_024_diversity.sql` | 2675 | `440d54771b1d5be4` |
| `migrations/migration_027_dream_pipeline.sql` | 10167 | `445a7a57869d96c1` |
| `migrations/migration_028_communities.sql` | 3863 | `d7e2f5cedd589404` |
| `migrations/migration_029_warden_untrusted_source.sql` | 3833 | `268f45ca53a7b4fe` |
| `migrations/migration_030_decision_units.sql` | 17159 | `241fbcabfa6acd4a` |
| `migrations/migration_031_qwen_tier.sql` | 1139 | `995f2e4cbf3f309a` |
| `migrations/migration_032_governance_proposals.sql` | 2990 | `a0a28a8301826fee` |
| `migrations/migration_033_embedding_provenance.sql` | 4334 | `712511a2571d3870` |
| `migrations/migration_039_gap_research_log_thinker.sql` | 7945 | `8825283265f6daf5` |
| `migrations/migration_040_sleep_run_lifecycle.sql` | 8130 | `7110f654e5ec69c1` |
| `migrations/migration_041_belief_quarantine.sql` | 8065 | `c09d085857957b88` |
| `migrations/migration_042_embedder_lock.sql` | 6491 | `8605e858ef34af93` |
| `migrations/migration_043_retire_encumbered_default.sql` | 6161 | `28dcb0834effc4aa` |
| `migrations/migration_044_seed_origin.sql` | 1506 | `0bc5ba92fcff4392` |
| `migrations/migration_045_derived_layer_stamp.sql` | 1317 | `e3c2a801859f297d` |
| `migrations/migration_046_marks.sql` | 28124 | `92ca1c466d0e4488` |
| `migrations/migration_047_brain_label.sql` | 1850 | `acead59c0af7f4ac` |
| `migrations/migration_048_persona_schema_text.sql` | 2108 | `88f6d02aed62e553` |
| `migrations/migration_049_owner_identifiers.sql` | 2555 | `7349b97be700420d` |
| `migrations/schema.sql` | 2640 | `1413cd5027588589` |

### `install` — Installers, wiring, acceptance gate, pinned requirements  ·  24 files, 1033435 bytes

| file | bytes | sha256 |
|---|---:|---|
| `install/CLAUDE.md.template` | 6780 | `a44033e0a1480fcb` |
| `install/accelerator_plan.py` | 29659 | `7f22a201a01d91fe` |
| `install/brain_is_new.py` | 6532 | `7f293ee6240788cd` |
| `install/cron_roster.json` | 14482 | `6e8edfb6d5b6cb6d` |
| `install/cron_roster.py` | 16908 | `04e651819dbcb74b` |
| `install/env_file.py` | 103038 | `b1b042a8c20444e7` |
| `install/fixtures/golden_vectors_nomic.json` | 144295 | `7ca287b27b7b7b91` |
| `install/fixtures/golden_vectors_qwen.json` | 191567 | `4e9f3a72527ad86f` |
| `install/golden_vectors.py` | 11503 | `2506aa15a6b2406c` |
| `install/install.ps1` | 76001 | `5cff155d0d0241e0` |
| `install/install_council.sh` | 9819 | `00321801f0b7207e` |
| `install/install_crons.sh` | 30519 | `6b03b2e2924908f6` |
| `install/install_persona_forge.sh` | 6973 | `2d5227f0c81ba56d` |
| `install/lay.py` | 17835 | `8f999142adbff635` |
| `install/lay_manifest.json` | 161176 | `40569e51bb1c91c4` |
| `install/merge_config.py` | 5440 | `c7347214852d554d` |
| `install/preflight.py` | 17258 | `ac6e9f4dc3909fbb` |
| `install/requirements.hashes.txt` | 1742 | `ca1b6241e2a83b32` |
| `install/requirements.txt` | 9850 | `17aa573d4ee42fa1` |
| `install/self_check.py` | 70367 | `b581e343e5e54025` |
| `install/tier1_probe.py` | 46426 | `2bb3012d78a2dca5` |
| `install/wire_persona.ps1` | 8937 | `dbe5d53cd295b4fc` |
| `install/wire_persona.sh` | 11581 | `74fd1142dfb545e3` |
| `install/write_set.json` | 34747 | `9ff7a1fa78f10561` |

### `seed` — Starter memories + schema-only blank DB  ·  4 files, 742004 bytes

| file | bytes | sha256 |
|---|---:|---|
| `seed/claude_memory_blank.db` | 573440 | `cb664ae580110910` |
| `seed/seed_denylist.json` | 2086 | `df402528c4e6477b` |
| `seed/seed_doctrine_queries.json` | 9963 | `fd82ba55ad934f7c` |
| `seed/seed_pack.json` | 156515 | `49c30cd2cd813e3c` |

### `hooks` — Host session bindings  ·  4 files, 55391 bytes

| file | bytes | sha256 |
|---|---:|---|
| `hooks/session_start_inject.py` | 25637 | `ccdbed9fe56bfdc8` |
| `hooks/voidloom_notify.py` | 20038 | `a4a21457d902a878` |
| `hooks/voidloom_precompact.py` | 7642 | `70bdb58da7c89d73` |
| `hooks/voidloom_signoff.py` | 2074 | `d19454fd7f28d62b` |

### `cron` — systemd units + timers  ·  48 files, 87103 bytes

| file | bytes | sha256 |
|---|---:|---|
| `cron/_config_dir.sh` | 854 | `d33909719f942d80` |
| `cron/platform-detection.sh` | 28640 | `39d1c0777070da5e` |
| `cron/setup-anti-recency-cron.sh` | 2294 | `76fc00d89b5aff11` |
| `cron/setup-arcane-manifest-cron.sh` | 2312 | `3fc1042bbdd09c1f` |
| `cron/setup-counterfactual-revisit-cron.sh` | 4247 | `b1626948da62247f` |
| `cron/setup-dreaming-cron.sh` | 4812 | `9f4168e132699ecb` |
| `cron/setup-gap-mapping-cron.sh` | 3490 | `ea99bd10e0e7e2df` |
| `cron/setup-self-eval-cron.sh` | 3504 | `b7b2e0ee1433136e` |
| `cron/setup-skill-graduation-cron.sh` | 3412 | `6d6014f50c2144fd` |
| `cron/setup-sleep-loop-cron.sh` | 4018 | `18164bf48e342726` |
| `cron/setup-whisper-digest-cron.sh` | 2670 | `9e40b5311ecaa189` |
| `cron/sleep-loop-config.json` | 467 | `c4631abd4b7d6b0c` |
| `cron/wizard-library-affect-probe.service` | 921 | `ca258075060ecb36` |
| `cron/wizard-library-affect-probe.timer` | 819 | `a44a376533a36aa0` |
| `cron/wizard-library-anti-recency.service` | 642 | `5f059b406e671aa6` |
| `cron/wizard-library-anti-recency.timer` | 529 | `2653d7de7f77d2aa` |
| `cron/wizard-library-arcane-manifest.service` | 835 | `307514ee6c4a1a05` |
| `cron/wizard-library-arcane-manifest.timer` | 637 | `a2567b8e292657de` |
| `cron/wizard-library-belief-scan.service` | 709 | `d038f00cb21b12a0` |
| `cron/wizard-library-belief-scan.timer` | 941 | `ee0bae2dcbd95752` |
| `cron/wizard-library-cognitive-map.service` | 531 | `00a6801d29a9ec67` |
| `cron/wizard-library-cognitive-map.timer` | 462 | `1b99e6b198d807fc` |
| `cron/wizard-library-counterfactual-revisit.service` | 543 | `f4ddbdf8fa4f0975` |
| `cron/wizard-library-counterfactual-revisit.timer` | 643 | `f7e547cef1dfa407` |
| `cron/wizard-library-dream-daytime.service` | 1393 | `829d86e0e0eb2534` |
| `cron/wizard-library-dream-daytime.timer` | 292 | `19c35eac409e2384` |
| `cron/wizard-library-dreaming.service` | 1836 | `210e097dba25a117` |
| `cron/wizard-library-dreaming.timer` | 407 | `d56a3f206614324c` |
| `cron/wizard-library-embed-backfill.service` | 1516 | `471787c3dfcccf69` |
| `cron/wizard-library-embed-backfill.timer` | 578 | `28ce043da7f1fe97` |
| `cron/wizard-library-gap-mapping.service` | 455 | `b8dfbea75a39f75e` |
| `cron/wizard-library-gap-mapping.timer` | 364 | `eadd17feb687207b` |
| `cron/wizard-library-gap-research.service` | 575 | `7e995bea81520db4` |
| `cron/wizard-library-gap-research.timer` | 475 | `60c70efc5628d089` |
| `cron/wizard-library-organ-run-log.service` | 431 | `2304cd1e6b37a764` |
| `cron/wizard-library-organ-run-log.timer` | 706 | `f4d490dea452eef3` |
| `cron/wizard-library-organ-yield.service` | 2294 | `ee3ac8ca687e8087` |
| `cron/wizard-library-organ-yield.timer` | 549 | `40d1ee611ffca70c` |
| `cron/wizard-library-pre-cognitive.service` | 1068 | `29139876c0595cc2` |
| `cron/wizard-library-pre-cognitive.timer` | 895 | `f22361d895bd2f1c` |
| `cron/wizard-library-self-eval.service` | 594 | `134ffb07d8f87b03` |
| `cron/wizard-library-self-eval.timer` | 371 | `a1918ec843630f33` |
| `cron/wizard-library-skill-graduation.service` | 672 | `d64fe7ec0f2fe9b9` |
| `cron/wizard-library-skill-graduation.timer` | 372 | `df71e646bbab7f41` |
| `cron/wizard-library-sleep-loop.service` | 956 | `d34aa8f67a2b2fa5` |
| `cron/wizard-library-sleep-loop.timer` | 356 | `641ee0f7ee764c9c` |
| `cron/wizard-library-whisper-digest.service` | 656 | `464dc44376c93acf` |
| `cron/wizard-library-whisper-digest.timer` | 360 | `bd0697288bdaafd3` |

### `capability` — Host capability detection  ·  2 files, 42364 bytes

| file | bytes | sha256 |
|---|---:|---|
| `capability/detect.py` | 38244 | `e06bfe5a04d3dd05` |
| `capability/detect_embed_model.sh` | 4120 | `c06e2dc9d34f9a5f` |

### `persona` — Persona skills, council voices, slash commands  ·  21 files, 90967 bytes

| file | bytes | sha256 |
|---|---:|---|
| `persona/commands/council.md` | 3936 | `5415b94897c74ba3` |
| `persona/commands/persona-forge.md` | 1029 | `172c4a3f627da2d5` |
| `persona/council_skills/council-architect/SKILL.md` | 5447 | `7440717a582ae803` |
| `persona/council_skills/council-dreamer/SKILL.md` | 5677 | `a406750a2569c8e8` |
| `persona/council_skills/council-seer/SKILL.md` | 4442 | `eda148cc8a16d258` |
| `persona/council_skills/council-skeptic/SKILL.md` | 5108 | `b5e2566ce8b78764` |
| `persona/council_skills/council-synthesizer/SKILL.md` | 6174 | `7a974ec29665188e` |
| `persona/skills/memory-operator/IDENTITY_OUTLINE.md` | 2120 | `d5ab527b2499bca6` |
| `persona/skills/memory-operator/RECALL_MAP_OUTLINE.md` | 2123 | `5c994596e93e076c` |
| `persona/skills/memory-operator/SKILL.md` | 2649 | `13bf697b3e52f8e4` |
| `persona/skills/persona-forge/BASELINE.md` | 5268 | `9fd9653dd94caafc` |
| `persona/skills/persona-forge/QUESTIONNAIRE.md` | 12786 | `f31084bb89331c6b` |
| `persona/skills/persona-forge/SKILL.md` | 12345 | `6feeb9128e58f399` |
| `persona/skills/persona-forge/TEMPLATES/SKILL.md.tmpl` | 1439 | `d0c3d696ed07cbc9` |
| `persona/skills/persona-forge/TEMPLATES/adaptive-recall-map.md.tmpl` | 442 | `b91b134c3892366c` |
| `persona/skills/persona-forge/TEMPLATES/growth_log.md.tmpl` | 593 | `c9704a72515ababd` |
| `persona/skills/persona-forge/TEMPLATES/operations-guide.md.tmpl` | 1116 | `b2439ed719af3bd9` |
| `persona/skills/persona-forge/TEMPLATES/persona-foundation.md.tmpl` | 1717 | `b97df3af46c71ccf` |
| `persona/skills/persona-forge/TEMPLATES/personality.json.tmpl` | 3196 | `72d7cda425b32b43` |
| `persona/skills/persona-forge/TEMPLATES/voice.md.tmpl` | 533 | `d66076ed2dea66a0` |
| `persona/skills/persona-forge/validate_persona.py` | 12827 | `7934df8f8d30fd1b` |

### `tools` — Maintainer-only: package gates + recall harness  ·  23 files, 247849 bytes

| file | bytes | sha256 |
|---|---:|---|
| `tools/build_compat.py` | 13047 | `50d60eb80a10ec52` |
| `tools/build_embedder_catalogue.py` | 9845 | `ea7b807681211a86` |
| `tools/build_manifest.py` | 23260 | `4cddcad2b7686d85` |
| `tools/cross_platform_audit.py` | 3993 | `6366535b31ea5f89` |
| `tools/gen_cron_audit.py` | 4882 | `87ffc4f49af6183b` |
| `tools/git-hooks/install.sh` | 1636 | `8f082db0063b91c6` |
| `tools/git-hooks/pre-commit` | 444 | `a7f0a54ab05bbcc4` |
| `tools/git-hooks/pre-push` | 1480 | `003a4705fe84f598` |
| `tools/gpu_pin_gate.py` | 44910 | `d12f50a060c7800b` |
| `tools/harness/assertions.sh` | 6583 | `e8ff4f2f4c85042c` |
| `tools/harness/check_must_retrieve.py` | 3545 | `f226112171ca8ed3` |
| `tools/harness/compare_recall.py` | 11022 | `67cc4326085289f2` |
| `tools/harness/corpus_presence.py` | 14716 | `2482bf32a76cd5a1` |
| `tools/harness/eval_queries.txt` | 1643 | `fbc6cf4fb99da2b8` |
| `tools/harness/eval_recall.sh` | 13373 | `db8b5714d965282d` |
| `tools/harness/must_retrieve.json` | 495 | `a7bba254e1b6aebb` |
| `tools/harness/no_regression_analysis.md` | 6942 | `d8dd4212c622cb79` |
| `tools/harness/run_gate.sh` | 6974 | `3ba26dda1c0601da` |
| `tools/harness/test_harness.py` | 17079 | `e794b0033a63dcfa` |
| `tools/leak_gate.py` | 15144 | `6da6d60672be6d93` |
| `tools/pii_gate.py` | 27149 | `2bc41b9e615cf2cc` |
| `tools/release_check.py` | 8916 | `398fa2b30641904f` |
| `tools/token_doctor.py` | 10771 | `daa32e1e692b4ea7` |

### `docs` — Documentation  ·  12 files, 231724 bytes

| file | bytes | sha256 |
|---|---:|---|
| `docs/COUNCIL_README.md` | 5392 | `58e0cca8f3bbeb74` |
| `docs/FIRST_NIGHT.md` | 17175 | `4b4c6dd69e761538` |
| `docs/GETTING_STARTED.md` | 19765 | `f22116939a3af066` |
| `docs/INSTRUCTIONS.md` | 4513 | `dc86c655f4b97c83` |
| `docs/LAYOUT.md` | 8372 | `fe1e3dc49492d39d` |
| `docs/ONBOARDING_GUIDE.md` | 58084 | `602f4de3f1bdb899` |
| `docs/OVERNIGHT_THINKER_SETUP.md` | 32195 | `a13b9c6016b7daf5` |
| `docs/PACKAGE_MANIFEST.md` | 45254 | (self -- not pinnable) |
| `docs/PERSONA_FORGE.md` | 12359 | `ddff9923016d7145` |
| `docs/RESTORE_MANIFEST.md` | 9212 | `02f030f64af73d0a` |
| `docs/gates/CORPUS_INDEX.md` | 7253 | `593555d97bc3cf5a` |
| `docs/gates/GATE_v1.md` | 12150 | `729190c119096cd6` |

### `(root)` — Front door: README, licence, installer, manifest  ·  11 files, 528863 bytes

| file | bytes | sha256 |
|---|---:|---|
| `.gitignore` | 6351 | `921af78d4a45fc62` |
| `CHANGELOG.md` | 81418 | `61e748d81c3d95af` |
| `CODE_OF_CONDUCT.md` | 837 | `d8a208bd8c0f35ff` |
| `COMPAT.json` | 3214 | `50da86faf390ed2c` |
| `CONTRIBUTING.md` | 7188 | `1afdadec1fd60f91` |
| `LICENSE` | 11362 | `73c162a8c72b5ed4` |
| `NOTICE` | 5076 | `62e8c13ba6352c7e` |
| `README.md` | 31707 | `908938e43eae1038` |
| `SECURITY.md` | 4404 | `1ff3bee478d80c74` |
| `install.sh` | 366073 | `ae36edb5e4b67542` |
| `uninstall.sh` | 11233 | `fb60ea56a943635c` |

### `.github` —   ·  9 files, 21943 bytes

| file | bytes | sha256 |
|---|---:|---|
| `.github/ISSUE_TEMPLATE/bug_report.yml` | 1636 | `2ee1f8c34d146bf7` |
| `.github/ISSUE_TEMPLATE/config.yml` | 223 | `bb3603653cf81185` |
| `.github/ISSUE_TEMPLATE/feature_request.yml` | 493 | `70a7deb422eededc` |
| `.github/pull_request_template.md` | 537 | `8ad5d52d0d783f1c` |
| `.github/workflows/ci.yml` | 3188 | `48b6637277556d4e` |
| `.github/workflows/clean-room.yml` | 3812 | `3be9fdc9ff93fd61` |
| `.github/workflows/leak-gate.yml` | 2864 | `af80abebedf099f0` |
| `.github/workflows/mac-cpu-route.yml` | 6281 | `d1cdfeb8f276764e` |
| `.github/workflows/mac-mps-probe.yml` | 2909 | `f935a6dd397646a5` |
