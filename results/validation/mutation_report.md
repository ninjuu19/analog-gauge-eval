# Validation report

- Run at: 2026-12-06T14:39:41+05:30
- Python: 3.13.9 on win32
- Unit tests: **PASS** (Ran 65 tests in 6.432s); full log in `unit_tests.log`
- Mutation score: **26 / 26 mutants killed**

Each mutant plants one deliberate bug in a copy of the code and reruns the tests.
"Killed" means at least one test failed, so the tests would catch that bug.

| Mutant | File | Planted bug | Result | Tests that caught it |
|---|---|---|---|---|
| needle_offset | `src/analog_eval/dial.py` | Needle drawn 3 units away from the labelled value (wrong ground truth). | killed | test_label_matches_needle_in_clean_image, test_counterweight_pointer_and_wedge, test_needle_points_at_the_true_value |
| scale_reversed | `src/analog_eval/dial.py` | Scale runs anticlockwise: every needle angle is mirrored. | killed | test_angle_endpoints_and_midpoint |
| value_off_scale | `src/analog_eval/dial.py` | Top of the scale (100) can never be drawn as a true value. | killed | test_random_value_is_on_the_grid |
| label_off_by_one | `src/analog_eval/dataset.py` | labels.csv records a value one unit away from the rendered needle. | killed | test_label_matches_needle_in_clean_image |
| contrast_noop | `src/analog_eval/conditions.py` | low_contrast condition silently leaves the image unchanged. | killed | test_every_other_condition_changes_the_image, test_low_contrast_reduces_spread |
| tolerance_strict | `src/analog_eval/scoring.py` | A reading exactly at the tolerance boundary is scored as wrong. | killed | test_reported_accuracy_matches_the_labels, test_cli_with_mock_model_end_to_end, test_tolerance_boundary |
| none_counts_correct | `src/analog_eval/scoring.py` | Unparsed or failed replies are scored as correct. | killed | test_summary_overall_and_per_condition, test_tolerance_boundary, test_worst_failures_unparsed_first_then_largest_error |
| accuracy_wrong_denominator | `src/analog_eval/scoring.py` | Reported accuracy is computed over the wrong number of images. | killed | test_reported_accuracy_matches_the_labels, test_summary_overall_and_per_condition |
| worst_failures_reversed | `src/analog_eval/scoring.py` | Worst-failures list shows the smallest errors first. | killed | test_worst_failures_unparsed_first_then_largest_error |
| negative_numbers_lost | `src/analog_eval/evaluate.py` | A reply of -3 is parsed as 3. | killed | test_extracts_first_number |
| one_retry_too_few | `src/analog_eval/evaluate.py` | The model is called one time fewer than max_retries allows. | killed | test_gives_up_after_max_retries |
| refusal_ignored | `src/analog_eval/evaluate.py` | A refused request is not flagged as an error. | killed | test_refusal_is_recorded_as_error |
| perspective_noop | `src/analog_eval/conditions.py` | perspective condition silently leaves the image unchanged. | killed | test_every_other_condition_changes_the_image, test_perspective_shrinks_the_far_side |
| perspective_inverted | `src/analog_eval/conditions.py` | Tilt goes the wrong way: the far side is enlarged instead of shrunk. | killed | test_perspective_shrinks_the_far_side |
| ollama_truncation_ignored | `src/analog_eval/models.py` | A cut-off Ollama reply is scored as if it were complete. | killed | test_truncated_reply_reports_stop_reason |
| ollama_missing_model_retried | `src/analog_eval/models.py` | A model that is not installed is retried per image instead of stopping the run. | killed | test_missing_model_is_setup_error |
| counterweight_wedge_on_pointer_side | `src/analog_eval/dial.py` | The counterweight wedge sits on the reading side, so the 'counterweight' images test nothing. | killed | test_counterweight_pointer_and_wedge |
| counterweight_not_rendered | `src/analog_eval/dataset.py` | The counterweight condition silently reuses the plain needle. | killed | test_counterweight_variant_is_the_same_dial_with_another_needle |
| real_error_over_max | `run_real.py` | Real-photo error divided by the scale maximum, not the span (wrong for gauges not starting at 0). | killed | test_span_not_max_is_the_denominator, test_error_is_percent_of_span_not_of_max |
| real_unusable_rows_scored | `run_real.py` | Photos marked unusable are loaded and scored. | killed | test_cli_with_mock_model_end_to_end, test_lookup_finds_real_and_synthetic_and_skips_unusable, test_real_photo_gets_the_real_photo_prompt, test_real_photo_scored_as_percent_of_span_like_run_real |
| wilson_normal_approximation | `compare.py` | Confidence interval uses the plain normal approximation (too narrow, zero-width at 0%). | killed | test_runs_from_both_datasets_are_joined_by_name, test_wilson_interval |
| gemini_daily_quota_retried | `src/analog_eval/models.py` | A daily-quota 429 is retried on every remaining image instead of stopping the run. | killed | test_daily_quota_stops_run |
| gemini_no_rate_spacing | `src/analog_eval/models.py` | Calls are not spaced out, so a free tier's per-minute limit is hit. | killed | test_calls_are_spaced_for_rate_limits |
| read_one_real_scored_in_units | `read_one.py` | The live demo scores a real photo in raw units instead of % of the gauge's span. | killed | test_lookup_finds_real_and_synthetic_and_skips_unusable, test_real_photo_scored_as_percent_of_span_like_run_real |
| pipeline_tolerance_widened | `run_pipeline.py` | The full pipeline scores with a looser tolerance than the config states. | killed | test_reported_accuracy_matches_the_labels |
| pipeline_cache_ignored | `run_pipeline.py` | Every run re-queries the model and appends duplicate raw replies. | killed | test_second_run_reuses_cached_replies |
