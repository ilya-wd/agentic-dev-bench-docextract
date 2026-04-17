# DocExtract Evaluation Specs

This directory contains feature specifications used in framework evaluation runs.

Each spec describes a task for an agent to implement on top of the DocExtract base system. Specs are designed to exercise different aspects of the codebase and test how different frameworks approach common development challenges.

## Available Specs

| # | File | Summary |
|---|---|---|
| 01 | `01-batch-performance.md` | Improve batch command to process documents concurrently |
| 02 | `02-add-anthropic-provider.md` | Add Anthropic Claude as a second LLM provider |
| 03 | `03-cross-cutting-confidence.md` | Add confidence scoring to extraction results |
| 04 | `04-bug-whitespace-regression.md` | Fix: strip whitespace from extracted string fields |
| 05 | `05-schema-evolution.md` | Add a new extraction schema for purchase orders |
| 06 | `06-web-interface.md` | Add a web API server for remote document extraction |

## How to Use

During an evaluation run, the evaluator provides the spec file to the agent. The agent reads it and implements the described feature. See `eval/harness.sh` for the full evaluation protocol.

**Do not modify spec files.** They are the evaluation inputs. Changes would invalidate the comparison.
